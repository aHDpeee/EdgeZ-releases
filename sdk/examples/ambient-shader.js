// Optional sensor grant. Changes only this plugin's own small canvas.
const marks = [
  {kind:"rect",x:0,y:0,right:1,bottom:1,color:"#FFFFFFFF"},
  {kind:"circle",x:0.5,y:0.5,radius:0.3,stroke:0.02,color:"#FFFF5500"}
];
function update(request) {
  const reading=request.system["sensor-readings"];
  const light=reading&&reading.records.find(row=>row.stringType==="android.sensor.light");
  const lux=light&&light.x;
  if(typeof lux!=="number"||!Number.isFinite(lux)||lux<0)return;
  // Dark environments -> stronger own-canvas tint; no history retained.
  const strength=Math.max(0,Math.min(0.75,0.75-lux/800));
  edgez.canvas.effects("ambient",[{id:"custom-dimmer",uniforms:{strength:[strength]}}]);
}
function show(request){
  edgez.canvas.dispose("ambient");
  edgez.canvas.create("ambient",5,5,20,20,marks);
  update(request);
}
edgez.define({
  activate(request){
    edgez.events.subscribe("kernel.viewport");
    edgez.events.subscribe("kernel.system.sensor-readings");
    show(request);
  },
  event(request){
    if(request.name==="kernel.viewport")show(request);
    else if(request.name==="kernel.system.sensor-readings")update(request);
  }
});
