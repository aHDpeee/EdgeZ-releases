edgez.define({
    activate(request) {
        edgez.commands.register("hello", "Hello from a plugin");
        if (request.storage.message === undefined) {
            edgez.storage.put("message", "Hello, EdgeZ!");
        }
    },
    command(request) {
        if (request.name === "hello") {
            edgez.storage.put("message", "Hello again!");
        }
    }
});
