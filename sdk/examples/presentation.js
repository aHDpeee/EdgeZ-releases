// Explicitly opened foreground screen. No activation overlay or sensitive grants.
function render(next) {
    edgez.presentation.render("Plugin screen", next ? "Second view" : "First view", [
        {kind:"rect",x:0,y:0,right:1,bottom:1,color:"#FF101010"},
        {kind:"circle",x:0.5,y:0.5,radius:0.25,stroke:0.025,color:next?"#FFFFFFFF":"#FFFF5500"}
    ], [{id:"next",label:"Change view"},{id:"close",label:"Close"}]);
}
edgez.define({
    event(request) {
        if(request.name==="kernel.presentation.open")render(false);
        else if(request.name==="kernel.presentation.action"){
            if(request.args.action==="close")edgez.presentation.close();
            else if(request.args.action==="next")render(true);
        }
    }
});
