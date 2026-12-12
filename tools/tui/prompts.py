"""Interactive single-select, grouped checkbox, text, and review prompts."""

from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import Callable, Iterable, TextIO

from tui.terminal import read_raw_key, style, supports_color, supports_tty_raw_mode


@dataclass(frozen=True)
class MenuOption:
    id: str
    label: str
    description: str = ""


@dataclass(frozen=True)
class CheckboxItem:
    id: str
    label: str
    group: str
    description: str = ""


@dataclass(frozen=True)
class CheckboxSelectionResult:
    selected: tuple[str, ...]
    action: str  # "confirm", "back", "cancel"


class CheckboxState:
    """Pure state machine for grouped checkbox selection with dependency hooks."""

    def __init__(
        self,
        items: Iterable[CheckboxItem],
        initial_selected: Iterable[str],
        resolve_selection: Callable[[Iterable[str]], tuple[tuple[str, ...], dict[str, tuple[str, ...]]]] | None = None,
        find_dependents: Callable[[str, Iterable[str]], tuple[str, ...]] | None = None,
    ) -> None:
        self.items = tuple(items)
        self.item_ids = tuple(item.id for item in self.items)
        self._resolve_selection = resolve_selection
        self._find_dependents = find_dependents
        self.selected: set[str] = set(initial_selected) & set(self.item_ids)
        self.required_by: dict[str, tuple[str, ...]] = {}
        self.notice: str = ""
        self._reconcile()

    def _reconcile(self) -> None:
        if self._resolve_selection is not None:
            ordered, req_by = self._resolve_selection(self.selected)
            self.selected = set(ordered)
            self.required_by = req_by
        else:
            self.required_by = {}

    def ordered_selected(self) -> tuple[str, ...]:
        return tuple(item.id for item in self.items if item.id in self.selected)

    def toggle(self, item_id: str) -> str:
        """Toggle item_id on or off, enforcing dependency rules. Returns status notice."""
        self.notice = ""
        if item_id not in self.item_ids:
            return ""

        if item_id in self.selected:
            if self._find_dependents is not None:
                dependents = self._find_dependents(item_id, self.selected)
                if dependents:
                    self.notice = (
                        f"Cannot uncheck {item_id}: required by {', '.join(dependents)}"
                    )
                    return self.notice
            self.selected.remove(item_id)
            self._reconcile()
            return ""

        self.selected.add(item_id)
        before = set(self.selected)
        self._reconcile()
        added = [sid for sid in self.item_ids if sid in self.selected and sid not in before]
        if added:
            self.notice = f"Auto-selected required prerequisite(s): {', '.join(added)}"
        return self.notice

    def toggle_all(self) -> str:
        """Toggle all items: select all if any unchecked, otherwise clear all."""
        self.notice = ""
        if len(self.selected) < len(self.items):
            self.selected = set(self.item_ids)
        else:
            self.selected = set()
        self._reconcile()
        return self.notice


def _safe_input(
    prompt_text: str,
    input_fn: Callable[[str], str] | None = None,
) -> str | None:
    reader = input if input_fn is None else input_fn
    try:
        return reader(prompt_text)
    except (EOFError, KeyboardInterrupt):
        return None


def prompt_menu(
    title: str,
    options: list[MenuOption],
    *,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    input_fn: Callable[[str], str] | None = None,
    force_fallback: bool = False,
) -> str | None:
    """Prompt the user to pick one MenuOption. Returns option.id or None if cancelled."""
    out = sys.stdout if stdout is None else stdout
    use_color = supports_color(out)

    if not options:
        return None

    if not force_fallback and supports_tty_raw_mode(stdin, out):
        index = 0
        while True:
            out.write("\033[2J\033[H")
            out.write(style(title, "bold", "cyan", enabled=use_color) + "\n\n")
            for idx, opt in enumerate(options):
                pointer = style(">", "bold", "green", enabled=use_color) if idx == index else " "
                label = style(opt.label, "bold", enabled=use_color) if idx == index else opt.label
                desc = f" — {opt.description}" if opt.description else ""
                out.write(f"  {pointer} {label}{style(desc, 'dim', enabled=use_color)}\n")
            out.write(
                "\n"
                + style("Controls: ↑/↓ or j/k move, Enter confirm, q/Esc cancel", "dim", enabled=use_color)
                + "\n"
            )
            out.flush()

            try:
                key = read_raw_key(stdin)
            except KeyboardInterrupt:
                return None

            if key in ("UP", "k"):
                index = (index - 1) % len(options)
            elif key in ("DOWN", "j"):
                index = (index + 1) % len(options)
            elif key == "ENTER":
                return options[index].id
            elif key in ("ESC", "q", "EOF"):
                return None

    # Numbered fallback mode
    out.write(f"\n{title}\n")
    for idx, opt in enumerate(options, start=1):
        desc = f" — {opt.description}" if opt.description else ""
        out.write(f"  {idx}. {opt.label}{desc}\n")
    out.flush()

    while True:
        raw = _safe_input("Select an option (number or 'q' to cancel) [1]: ", input_fn)
        if raw is None:
            return None
        trimmed = raw.strip().lower()
        if trimmed in ("q", "quit", "cancel"):
            return None
        if trimmed == "":
            return options[0].id
        if trimmed.isdigit():
            choice = int(trimmed)
            if 1 <= choice <= len(options):
                return options[choice - 1].id
        out.write(f"Invalid selection: {raw!r}\n")
        out.flush()


def prompt_checkboxes(
    title: str,
    subtitle: str,
    items: list[CheckboxItem],
    initial_selected: Iterable[str],
    *,
    resolve_selection: Callable[[Iterable[str]], tuple[tuple[str, ...], dict[str, tuple[str, ...]]]] | None = None,
    find_dependents: Callable[[str, Iterable[str]], tuple[str, ...]] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    input_fn: Callable[[str], str] | None = None,
    force_fallback: bool = False,
) -> CheckboxSelectionResult:
    """Prompt user with a grouped checkbox list and dependency handling."""
    out = sys.stdout if stdout is None else stdout
    use_color = supports_color(out)
    state = CheckboxState(
        items,
        initial_selected,
        resolve_selection=resolve_selection,
        find_dependents=find_dependents,
    )

    if not items:
        return CheckboxSelectionResult(selected=(), action="confirm")

    if not force_fallback and supports_tty_raw_mode(stdin, out):
        cursor = 0
        while True:
            out.write("\033[2J\033[H")
            out.write(style(title, "bold", "cyan", enabled=use_color) + "\n")
            out.write(style(subtitle, "dim", enabled=use_color) + "\n\n")
            current_group = None
            for idx, item in enumerate(items):
                if item.group != current_group:
                    current_group = item.group
                    out.write(style(f"[{current_group}]", "bold", "blue", enabled=use_color) + "\n")
                pointer = style(">", "bold", "green", enabled=use_color) if idx == cursor else " "
                checked = "[x]" if item.id in state.selected else "[ ]"
                req_by = state.required_by.get(item.id, ())
                req_note = f" (required by {', '.join(req_by)})" if req_by else ""
                desc = f" — {item.description}" if item.description else ""
                out.write(
                    f"  {pointer} {checked} {item.label}"
                    f"{style(req_note, 'yellow', enabled=use_color)}"
                    f"{style(desc, 'dim', enabled=use_color)}\n"
                )

            if state.notice:
                out.write("\n" + style(state.notice, "yellow", enabled=use_color) + "\n")

            out.write(
                "\n"
                + style(
                    "Controls: ↑/↓ move, Space toggle, a toggle all, Enter confirm, b back, q/Esc cancel",
                    "dim",
                    enabled=use_color,
                )
                + "\n"
            )
            out.flush()

            try:
                key = read_raw_key(stdin)
            except KeyboardInterrupt:
                return CheckboxSelectionResult(selected=state.ordered_selected(), action="cancel")

            if key in ("UP", "k"):
                cursor = (cursor - 1) % len(items)
            elif key in ("DOWN", "j"):
                cursor = (cursor + 1) % len(items)
            elif key == "SPACE":
                state.toggle(items[cursor].id)
            elif key == "a":
                state.toggle_all()
            elif key == "ENTER":
                return CheckboxSelectionResult(selected=state.ordered_selected(), action="confirm")
            elif key == "b":
                return CheckboxSelectionResult(selected=state.ordered_selected(), action="back")
            elif key in ("ESC", "q", "EOF"):
                return CheckboxSelectionResult(selected=state.ordered_selected(), action="cancel")

    # Non-TTY numbered fallback
    while True:
        out.write(f"\n{title}\n{subtitle}\n")
        current_group = None
        for idx, item in enumerate(items, start=1):
            if item.group != current_group:
                current_group = item.group
                out.write(f"\n  [{current_group}]\n")
            checked = "[x]" if item.id in state.selected else "[ ]"
            req_by = state.required_by.get(item.id, ())
            req_note = f" (required by {', '.join(req_by)})" if req_by else ""
            out.write(f"  {idx}. {checked} {item.label}{req_note}\n")
        if state.notice:
            out.write(f"\nNotice: {state.notice}\n")
        out.flush()

        raw = _safe_input(
            "\nEnter numbers to toggle (comma-separated), 'a' all, Enter to confirm, 'b' back, 'q' cancel: ",
            input_fn,
        )
        if raw is None:
            return CheckboxSelectionResult(selected=state.ordered_selected(), action="cancel")
        trimmed = raw.strip().lower()
        if trimmed == "":
            return CheckboxSelectionResult(selected=state.ordered_selected(), action="confirm")
        if trimmed in ("q", "quit", "cancel"):
            return CheckboxSelectionResult(selected=state.ordered_selected(), action="cancel")
        if trimmed in ("b", "back"):
            return CheckboxSelectionResult(selected=state.ordered_selected(), action="back")
        if trimmed == "a":
            state.toggle_all()
            continue

        tokens = [tok.strip() for tok in trimmed.split(",") if tok.strip()]
        if not tokens or not all(tok.isdigit() for tok in tokens):
            out.write(f"Invalid input: {raw!r}\n")
            out.flush()
            continue

        for tok in tokens:
            num = int(tok)
            if 1 <= num <= len(items):
                state.toggle(items[num - 1].id)
            else:
                out.write(f"Out-of-range index: {num}\n")
                out.flush()


def prompt_text(
    prompt_label: str,
    default: str = "",
    *,
    input_fn: Callable[[str], str] | None = None,
) -> str | None:
    """Prompt for a text value with an optional default. Returns None on EOF/interrupt."""
    suffix = f" [{default}]" if default else ""
    raw = _safe_input(f"{prompt_label}{suffix}: ", input_fn)
    if raw is None:
        return None
    stripped = raw.strip()
    return stripped if stripped else default


def prompt_review_action(
    summary_lines: list[str],
    diff_lines: list[str],
    *,
    stdout: TextIO | None = None,
    input_fn: Callable[[str], str] | None = None,
) -> str:
    """Display summary and optionally toggle diff; return 'apply', 'back', or 'cancel'."""
    out = sys.stdout if stdout is None else stdout
    show_diff = False

    while True:
        out.write("\n" + "\n".join(summary_lines) + "\n")
        if show_diff:
            out.write("\n" + ("".join(diff_lines) if diff_lines else "(No text diffs)\n"))
        out.flush()

        prompt = "[y] Apply, [d] Toggle diff, [b] Back, [q] Cancel [q]: "
        raw = _safe_input(prompt, input_fn)
        if raw is None:
            return "cancel"
        choice = raw.strip().lower()
        if choice in ("y", "yes"):
            return "apply"
        if choice == "d":
            show_diff = not show_diff
            continue
        if choice in ("b", "back"):
            return "back"
        if choice in ("", "q", "n", "no", "quit", "cancel"):
            return "cancel"
        out.write(f"Invalid choice: {raw!r}\n")
        out.flush()
