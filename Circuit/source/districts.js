function makeDistricts(paddock){
 const kit=circuitWorkshop(paddock);
 buildTerraces(kit);
 buildCrossings(kit);
 buildStonework(kit);
 buildViaduct(kit);
 buildHillTown(kit);
 villageLanes(kit);
 raceWeekend(kit);
 const display=timekeeper(kit),yachts=waterTown(kit),traffic=reservoirBridge(kit),water=makeReservoir(kit),refresh=kit.seal();
 return {
    group:kit.whole,
    update(clock,camera,level,load=0){
      yachts(clock);traffic(clock);refresh(camera.position,level,load);display(state);
      return water(clock,camera,level,load)
    }
 }
}
