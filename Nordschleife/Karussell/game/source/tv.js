      // Fixed camera positions for each cut. The telephoto pans in world
      // space with a slight lead, without inheriting the car's banking angle.
      const delay=Math.min(.022,.004+dt*.42);
      const cell=karBroadcast(v.s,eye,station);station=cell;
      const forward=clamp(v.speed*delay,.08,.75);
      target.set(v.x+Math.sin(v.yaw)*forward,v.y+.62,v.z-Math.cos(v.yaw)*forward);
      aim.copy(target);
      const halfHeight=karBroadcast.seats[cell][4]*Math.max(1,1.56/aspect);
      fov=clamp(2*Math.atan(halfHeight/Math.max(1.,target.distanceTo(eye)))*180/Math.PI,7,73);
    }
