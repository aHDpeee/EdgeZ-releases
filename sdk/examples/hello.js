// P31 fixture. No target command or sensitive permission needed.
edgez.define({
    activate(request) {
        edgez.commands.register("hello", "Hello from a plugin");
        edgez.storage.put("message", "Hello, EdgeZ!");
        edgez.events.subscribe("kernel.viewport");
        edgez.overlays.create("hello", "Hello, EdgeZ!", 0, 0, 25, 10);
    },
    command(request) {
        if (request.name === "hello") {
            edgez.overlays.update("hello", request.storage.message);
        }
    },
    event(request) {
        if (request.name === "kernel.viewport") {
            // Viewport invalidates old surfaces; recreate explicitly.
            edgez.overlays.dispose("hello");
            edgez.overlays.create("hello", String(request.args.width), 0, 0, 25, 10);
        }
    }
});
