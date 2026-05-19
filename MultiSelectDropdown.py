from __future__ import annotations

from typing import Generic, Iterable, TypeVar

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.events import Blur, Click, DescendantBlur, MouseDown, MouseEvent
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static, SelectionList
from textual.widgets.selection_list import Selection


T = TypeVar("T")


class MultiSelectDropdown(Widget, Generic[T], can_focus=True):
    BINDINGS = [
        Binding("enter,space", "toggle_popup", "Open/Close", show=False),
        Binding(
            "escape",
            "close_popup",
            "Close",
        ),
    ]

    DEFAULT_CSS = """
    MultiSelectDropdown {
        height: auto;
        min-height: 3;
        background: transparent;
        color: $text;
        padding: 0;
    }

    MultiSelectDropdown > .msd-current {
        height: auto;
        width: 1fr;
        min-height: 3;
        content-align: left middle;
        padding: 0 1;
        background: $surface;
        color: $text;
        border: tall transparent;
    }

    MultiSelectDropdown:focus > .msd-current {
        border: tall $border;
    }

    MultiSelectDropdown > .msd-popup {
        display: none;
        padding: 0;
    }

    MultiSelectDropdown.-open > .msd-popup {
        display: block;
    }

    MultiSelectDropdown > .msd-popup SelectionList {
        height: auto;
        max-height: 14;
        overlay: screen;
    }
    """

    expanded: reactive[bool] = reactive(False)
    selected_values: reactive[list[T]] = reactive([])
    _restore_focus_on_close: bool = False

    class Changed(Message):
        def __init__(self, widget: "MultiSelectDropdown[T]", values: list[T]) -> None:
            self.widget = widget
            self.values = values
            super().__init__()

    def __init__(
        self,
        options: Iterable[tuple[str, T, bool]] | Iterable[tuple[str, T]],
        *,
        title: str = "Select",
        id: str | None = None,
    ) -> None:
        super().__init__(id=id)
        self.title = title
        self._options: list[tuple[str, T, bool]] = []
        self._return_focus_to: Widget | None = None

        for item in options:
            if len(item) == 3:
                label, value, initial = item
            else:
                label, value = item
                initial = False
            self._options.append((label, value, initial))

    def compose(self) -> ComposeResult:
        summary = Static(self.title)
        summary.add_class("msd-current")
        summary.can_focus = False
        yield summary
        with Container(classes="msd-popup"):
            yield SelectionList[T](
                *[
                    Selection(label, value, initial)
                    for label, value, initial in self._options
                ]
            )

    def on_mount(self) -> None:
        self.selected_values = list(self.query_one(SelectionList).selected)

    def _summary(self) -> Static:
        return self.query_one(".msd-current", Static)

    def _selection_list(self) -> SelectionList[T]:
        return self.query_one(SelectionList)

    def watch_expanded(self, expanded: bool) -> None:
        self.set_class(expanded, "-open")
        if expanded:
            self._selection_list().focus()
        elif self._restore_focus_on_close:
            if self._return_focus_to is not None and self._return_focus_to.is_mounted:
                self._return_focus_to.focus()
        self._restore_focus_on_close = False

    def watch_selected_values(self, values: list[T]) -> None:
        self.post_message(self.Changed(self, values))

    def action_toggle_popup(self) -> None:
        if not self.expanded:
            self._return_focus_to = self.app.focused
            self._restore_focus_on_close = False
            self.expanded = True
        else:
            self._restore_focus_on_close = True
            self.expanded = False

    def action_close_popup(self) -> None:
        self._restore_focus_on_close = True
        self.expanded = False

    def on_click(self, event: Click) -> None:
        if event.control is self._summary():
            self.expanded = not self.expanded
            event.stop()

    def on_selection_list_selection_toggled(
        self, event: SelectionList.SelectionToggled[T]
    ) -> None:
        self.selected_values = list(self._selection_list().selected)

    def on_selection_list_selected_changed(
        self, event: SelectionList.SelectedChanged[T]
    ) -> None:
        self.selected_values = list(self._selection_list().selected)

    def on_descendant_blur(self, event: DescendantBlur) -> None:
        if self.expanded:
            self._restore_focus_on_close = False
            self.expanded = False
