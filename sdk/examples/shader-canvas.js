// Explicitly installed SDK example. No external pixels or touch capture.
const ids = ["dithering","grayscale","bw-threshold","reduce-shades","edge-detection",
  "corner-detection","crt","custom-dimmer","magnifier-laser","water-ripples","pixel-scramble"];
const marks = [
  {kind:"rect",x:0,y:0,right:1,bottom:1,color:"#FF151515"},
  {kind:"rect",x:0.1,y:0.1,right:0.6,bottom:0.5,color:"#FFFFFFFF"},
  {kind:"circle",x:0.72,y:0.55,radius:0.22,stroke:0,color:"#FFFF5500"},
  {kind:"line",x:0.1,y:0.8,right:0.9,bottom:0.8,stroke:0.04,color:"#FF0099FF"}
];
function select(id) {
  if(!ids.includes(id)) return;
  edgez.canvas.effects("effects",[{id,uniforms:{}}]);
  edgez.storage.put("effect",id);
}
function show(request) {
  edgez.canvas.dispose("effects");
  edgez.canvas.create("effects",25,25,50,45,marks);
  select(ids.includes(request.storage.effect)?request.storage.effect:"dithering");
}
edgez.define({
  activate(request) {
    edgez.commands.register("select","Preview named effect",{value:{type:"text",required:true}});
    edgez.commands.register("ripple","Play water ripple");
    edgez.events.subscribe("kernel.viewport");
    show(request);
  },
  command(request) {
    if(request.name==="select")select(request.args.value);
    else if(request.name==="ripple") {
      edgez.canvas.effects("effects",[{id:"water-ripples",uniforms:{pointer:[0.5,0.5],progress:[0]}}]);
      edgez.canvas.animate("effects","water-ripples","progress",1,1200);
      edgez.storage.put("effect","water-ripples");
    }
  },
  event(request){if(request.name==="kernel.viewport")show(request);}
});
