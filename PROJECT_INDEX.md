# PROJECT_INDEX.md — DesktopCountdown v2.0

Token-efficient architecture & maintenance guide for AI coding agents.

## 1. Overview & Stack
- **Entry / Single-file app**: `countdown.pyw` (Python `3.10.11`, Tkinter + Pillow `12.0.0` + `ctypes` Win32 APIs).
- **Packaging**: PyInstaller `6.22.3` (`--onedir --windowed`) -> `DesktopCountdown.exe` + `_internal/`.
- **Config**: `countdown_config.json` (adjacent to exe/script, auto-created/saved via `load_cfg` / `save_cfg`).
- **Docs**: `README.md`, `使用说明_中文.md`, `Lis-moi_FR.md`.
- **Release archive**: `DesktopCountdown_v2.0.zip` (excludes `countdown_config.json`).

## 2. Code Map (`countdown.pyw`, top-to-bottom)
| Section | Key Symbols | Responsibility |
|---|---|---|
| Win32 Layered/Input | `_update_layered_window`, `_cursor_pos`, `_left_pressed` | `UpdateLayeredWindow` RGBA blit, global cursor & LMB polling |
| Config & Themes | `DEFAULT_CFG`, `THEMES`, `THEME_NAMES`, `TRANS_KEY='#000000'`, `TRANS_THEMES`, `LANG`, `THEME_TRANS` | 17 themes (7 transparent), `zh`/`en`/`fr` i18n, defaults |
| Config I/O & Helpers | `load_cfg`, `save_cfg`, `parse_target`, `_is_light_bg`, `_reminder_state_color`, `_draw_hourglass_rgba` | Clamped config load/save, target parser, 4x supersampled RGBA hourglass |
| App Init & Window | `CountdownApp.__init__`, `_migrate_dpi_geometry`, `_build_window`, `_build_ui` | DPI migration, borderless window (`overrideredirect(True)`), widget tree |
| Widget Hierarchy | `main` -> `drag_bar` (`drag_indicator`), `bar` (`btn_clock`, `btn_pin`, `btn_theme`, `btn_set`, `btn_mini`, `btn_close`), `sub_frame` (`sub_lbl`, `curr_time_lbl`), `time_container` (`time_lbl`), `todo_frame` (`todo_box`, `bottom_bar` -> `btn_add`, `btn_reminder`) | Main UI layout; `toggle_mini` hides all except `time_container` |
| Font & Size Scaling | `_text_pixel_size`, `_fit_size`, `_mini_geo_for_size`, `_adjust_fonts`, `_todo_sizes`, `_restyle_todos` | Proportional font scaling; widens window if `< COMFORT (14)` |
| Transparent Layer | `_init_bigtext_layer`, `_collect_text_items`, `_collect_hourglass_spec`, `_hover_border_state`, `_render_text_layer`, `_update_bigtext_layer`, `_poll_bigtext_layer` | 20ms poll rendering all text, hourglass RGBA, and hover-revealed 1px border onto `WS_EX_LAYERED \| WS_EX_TRANSPARENT` overlay |
| Theme & Modes | `_apply_theme`, `toggle_mini`, `toggle_topmost`, `toggle_clock`, `toggle_theme` | Theme switching, mini mode, clock/countdown toggle |
| Reminder (v2.0) | `_update_reminder_btn`, `_on_reminder_btn_click`, `_on_reminder_btn_double`, `toggle_reminder`, `reset_reminder`, `_check_reminder`, `_show_reminder_popup`, `_poll_transparent_hover`, `_show_reminder_tip` | 260ms click/dbl-click debounce, green/red hourglass, bell + topmost popup, hover tip |
| Tick Loop | `_tick` | 1000ms loop; calls `_check_reminder()` at top before clock/countdown branch |
| Move / Resize / Input | `start_move`/`do_move`, `_edge_dir_from_point`, `_click_target`, `_dispatch_click`, `_is_control_at`, `_poll_resize_edges`, `on_mousewheel` | 8-dir resize + 20ms global mouse polling for transparent themes |
| Todos & Dialogs | `refresh_todos`, `add_todo`, `edit_todo`, `toggle_todo`, `del_todo`, `open_size_dialog`, `_refresh_texts`, `open_settings` | Todo CRUD, settings dialog (with screen bounds clamp) |
| Entrypoint | `_ICON_B64`, `_enable_dpi_awareness`, `_set_icon`, `main` | Per-monitor DPI awareness v2, base64 `.ico`, `mainloop()` |

## 3. Config Schema (`countdown_config.json`)
- `target`: `str` (`""` or `"YYYY-MM-DD HH:MM"`).
- `topmost`: `bool` (`True`).
- `theme_name`: `str` (key of `THEMES`, default `'深色'`).
- `alpha` / `text_alpha`: `float` (`0.1–1.0`, defaults `0.95` / `1.0`).
- `width`, `height`, `x`, `y`, `mini_width`, `mini_height`, `mini_x`, `mini_y`: `int | None` (clamped >= `60x28` in `load_cfg`, >= `160x120` in `_build_window` normal mode).
- `todos`: `list[{"text": str, "done": bool}]`.
- `lang`: `'zh' | 'en' | 'fr'`.
- `show_clock`: `bool` (`False`).
- `dpi_aware`: `bool` (set on first DPI migration).
- `reminder_enabled`: `bool` (`False` by default; persisted on toggle).
- `reminder_minutes`: `int` (`1–1440`, default `60`).
- `reminder_text`: `str` (`""` = use `LANG[lang]['rem_default_msg']`).

## 4. Critical Invariants & Gotchas
1. **Transparent theme dual-channel**: Never rely on `-transparentcolor` alone for text/icons (causes ClearType color fringes). `btn_reminder` uses a `TRANS_KEY` (`#000000`) placeholder `PhotoImage` to keep widget hitbox dimensions, while `_update_bigtext_layer` composites the real RGBA hourglass onto `_layer_win` (always `crop` to window bounds before `alpha_composite`).
2. **Global mouse polling registration**: Any interactive widget added to the main window MUST be added to both `_click_target()` and `_is_control_at()`, or clicks will pass through in transparent themes.
3. **Pillow 12**: `Image.ANTIALIAS` is removed. Use `getattr(getattr(_PILImage, 'Resampling', _PILImage), 'LANCZOS', 1)`.
4. **PhotoImage GC**: Keep Tkinter `PhotoImage` references on `self` (e.g. `self._rem_photo`) or on `Toplevel` (`pop._icon_ref`).
5. **Mode independence**: `_check_reminder()` MUST stay at the top of `_tick()` so reminders fire in countdown, clock, and mini modes.
6. **Shell**: Windows PowerShell 5.1 — do NOT use `&&` or `||`; use `;` or newlines. Close running `DesktopCountdown.exe` before overwriting `.exe` or `_internal/`.

## 5. Verify & Build Commands (PowerShell 5.1)
```powershell
# 1. Syntax + AST method integrity check
& "C:\Program Files\Python310\python.exe" -c "import ast, py_compile; p=r'countdown.pyw'; py_compile.compile(p, doraise=True); tree=ast.parse(open(p,encoding='utf-8').read()); cls=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='CountdownApp'][0]; defs={n.name for n in cls.body if isinstance(n,ast.FunctionDef)}; calls={n.func.attr for n in ast.walk(cls) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='self'}; missing=sorted(calls-defs); assert not missing, missing; print('PASS')"

# 2. Clean build to %TEMP% and replace exe/_internal (ensure DesktopCountdown.exe is closed first)
$b = Join-Path $env:TEMP "dc_build"
if (Test-Path $b) { Remove-Item -Recurse -Force $b }
& "C:\Program Files\Python310\Scripts\pyinstaller.exe" --noconfirm --onedir --windowed --name DesktopCountdown --icon "app.ico" --add-data "app.ico;." --workpath "$b\work" --distpath "$b\dist" --specpath "$b" "countdown.pyw"
Remove-Item -Recurse -Force "_internal"
Copy-Item -Recurse -Force "$b\dist\DesktopCountdown\_internal" "_internal"
Copy-Item -Force "$b\dist\DesktopCountdown\DesktopCountdown.exe" "DesktopCountdown.exe"
Remove-Item -Recurse -Force $b
```
