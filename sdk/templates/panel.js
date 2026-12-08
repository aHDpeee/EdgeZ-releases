// A visible panel. No storage, network, device-data access or background work.
edgez.define({
    validate(request) { return request.config.length === 0; },
    event(request) {
        if (request.name === "kernel.presentation.open") {
            edgez.presentation.render("Hello, EdgeZ", "Your first plugin.", [], [
                {id: "hello", label: "Say hello"}, {id: "close", label: "Close"}
            ]);
        } else if (request.name === "kernel.presentation.action") {
            if (request.args.action === "hello") {
                edgez.presentation.render("Hello, EdgeZ", "It works.", [], [
                    {id: "close", label: "Close"}
                ]);
            } else {
                edgez.presentation.close();
            }
        }
    }
});
