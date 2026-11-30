"""Trackpad gestures for the zoomable views (macOS).

- Two-finger scroll: Tk 9 sends <TouchpadScroll>; we pan with it.
- Pinch: Tk has no pinch event, so on macOS a Cocoa event monitor (pyobjc) collects
  the magnification. The Cocoa handler only stores numbers: calling Tk from inside it
  would run Tcl in the middle of Tk's own event processing, so the zoom is applied
  from a Tk timer instead.
Without pyobjc everything else still works (mouse wheel, Cmd/Ctrl + scroll, buttons).
"""
import sys

_targets = []           # (widget, callback(factor, x, y))
_pending = [1.0]        # accumulated pinch factor since the last poll
_monitor = None
_root = None


def available():
    return _monitor is not None


def install(root):
    """Call once with the Tk root."""
    global _monitor, _root
    _root = root
    if sys.platform != "darwin" or _monitor is not None:
        return
    try:
        import AppKit
    except Exception:
        return

    def handler(event):
        try:
            _pending[0] *= 1.0 + float(event.magnification())
        except Exception:
            pass
        return event

    try:
        _monitor = AppKit.NSEvent.addLocalMonitorForEventsMatchingMask_handler_(AppKit.NSEventMaskMagnify, handler)
        _monitor_handler.append(handler)      # keep the Python callable alive
    except Exception:
        _monitor = None
        return
    root.after(20, _poll)


_monitor_handler = []


def _poll():
    f = _pending[0]
    if abs(f - 1.0) > 1e-4:
        _pending[0] = 1.0
        try:
            px, py = _root.winfo_pointerxy()
            w = _root.winfo_containing(px, py)
        except Exception:
            w = None
        while w is not None:
            for tw, cb in _targets:
                if tw is w:
                    try:
                        cb(f, px - w.winfo_rootx(), py - w.winfo_rooty())
                    except Exception:
                        pass
                    w = None
                    break
            else:
                w = w.master
                continue
            break
    _root.after(20, _poll)


def on_pinch(widget, callback):
    """callback(factor, x, y): factor > 1 zooms in, x, y = pointer in widget pixels."""
    _targets.append((widget, callback))


def touchpad_deltas(widget, event):
    """(dx, dy) in pixels of a <TouchpadScroll> event."""
    try:
        dx, dy = widget.tk.splitlist(widget.tk.call("::tk::PreciseScrollDeltas", event.delta))
        return float(dx), float(dy)
    except Exception:
        return 0.0, 0.0


def is_zoom_modifier(event):
    """Command (macOS) or Control held."""
    return bool(event.state & 0x4) or (sys.platform == "darwin" and bool(event.state & 0x8))
