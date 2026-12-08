// Read-only system monitor fixture. Explicit capabilities listed in system-info.md.
function show(request) {
    const power = request.system.power;
    const display = request.system.display;
    const battery = power && power.values.batteryPercent;
    const hz = display && display.values.refreshHz;
    const text = (battery === undefined ? "Battery unavailable" : Math.round(battery) + "%") +
        (hz === undefined ? "" : " · " + Math.round(hz) + " Hz");
    // Managed surfaces are invalidated on rotation. Recreate safely.
    edgez.overlays.dispose("monitor");
    edgez.overlays.create("monitor", text, 0, 0, 30, 8);
}
edgez.define({
    activate(request) {
        edgez.events.subscribe("kernel.system.power");
        edgez.events.subscribe("kernel.system.display");
        edgez.events.subscribe("kernel.viewport");
        show(request);
    },
    event(request) { show(request); }
});
