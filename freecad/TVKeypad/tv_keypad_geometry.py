"""Shared R9 geometry. One implementation for FreeCAD Part and CadQuery.
Dimensions mm, angle degrees; wall Y=0, room Y<0. No GUI required.
"""
import math
SPEC=[
 ('L',108.,'Housing length / STL'),('W',45.,'Housing width / STL'),('angle',25.,'Tilt from horizontal / design'),('tv_depth',100.,'TV front from wall / estimate'),('extra',15.,'Key center beyond TV / design'),
 ('wall',2.6,'Housing wall'),('floor',3.,'Housing floor'),('corner',3.,'Outer corner radius'),('body_h',13.5,'Housing split height'),('lip_height',4.5,'Lip above cap base at rest / supplied project'),('roof_t',1.5,'Retaining lip thickness / supplied project'),
 ('pcb_l',96.,'PCB length / estimate'),('pcb_w',30.,'PCB width / estimate'),('pcb_t',1.6,'PCB thickness / estimate'),('pcb_x',6.,'PCB left in housing / estimate'),('pcb_y',7.5,'PCB front in housing / estimate'),('pcb_z',6.5,'PCB underside / estimate'),('pcb_under',3.5,'Max underside components / estimate'),('pcb_hole',2.2,'PCB screw hole / estimate'),('pcb_pilot',1.7,'PCB M2 pilot / calibrate'),('pcb_post',5.,'PCB standoff diameter'),
 ('p1x',9.15,'Old STL peg 1 X'),('p1y',9.67,'Old STL peg 1 Y'),('p2x',9.15,'Old STL peg 2 X'),('p2y',34.82,'Old STL peg 2 Y'),('p3x',98.5,'Old STL peg 3 X'),('p3y',10.1,'Old STL peg 3 Y'),('p4x',98.5,'Old STL peg 4 X'),('p4y',35.1,'Old STL peg 4 Y'),
 ('key_x0',22.3,'First switch X / STL'),('pitch',21.1,'Switch pitch / STL'),('key_y',22.5,'Switch center Y / STL'),('switch_w',15.6,'MX flange width / Cherry reference'),('switch_h',11.6,'MX housing above PCB / Cherry reference'),('stem_w',4.,'Nominal male cross span / estimate'),('stem_h',3.6,'MX stem above body / Cherry reference'),('stem_arm',1.10,'Male cross arm / estimate'),('switch_well_d',6.8,'Required center clearance diameter / design hypothesis'),('switch_well_depth',4.2,'Required center clearance depth / design hypothesis'),
 ('usb_x',32.6,'USB center X / STL'),('usb_w',15.,'USB plug opening width / design'),('usb_z',3.5,'USB opening lower Z'),('usb_h',7.5,'USB opening height'),('usb_conn_w',9.,'USB connector width / estimate'),('usb_conn_h',3.2,'USB connector height / estimate'),('usb_conn_len',6.5,'USB connector length / estimate'),('usb_conn_top',6.7,'USB connector upper Z / estimate'),
 ('cap_rest_pcb',13.,'Cap base above PCB underside / supplied project'),('cap_h',11.,'Keycap height / supplied project'),('cap_base_w',18.,'Keycap base width / supplied project'),('cap_base_l',18.,'Keycap base length / supplied project'),('cap_top_w',13.,'Key top width / supplied project'),('cap_top_l',14.,'Key top length / supplied project'),('key_clearance',.5,'Lip clearance each side / supplied project'),('hole_radius',.6,'Opening corner radius / supplied project'),('travel',4.,'Key travel / estimate'),('socket_mode',1.,'0 blank; 1 cross; 2 rectangle; 3 circle'),('socket_span',4.15,'Socket span / unverified'),('socket_width',1.27,'Printed socket arm width / calibrate'),('socket_depth',3.4,'Blind socket depth / calibrate'),('cap_boss_d',6.2,'Stem boss outside diameter'),('cap_boss_reach',10.6,'Depth of boss from key top; align with stem'),('cap_wall',1.,'Keycap wall'),('cap_top_skin',2.5,'Top wall thickness before dish'),('arrow_depth',.5,'Arrow engraving depth'),('cap_dish',.65,'Cylindrical top depression'),('cap_round',.8,'Rounded corners'),('socket_entry',.20,'Socket mouth enlargement'),
 ('cover_edge',4.5,'Cover screw inset'),('cover_boss',6.2,'Cover screw boss diameter'),('cover_pilot',2.5,'M3 pilot / calibrate'),('cover_clear',3.3,'M3 clearance'),('cover_head',6.2,'Cover head recess diameter'),('cover_head_depth',1.,'Cover head recess depth'),('mount_spacing',17.,'Two central housing screws, center distance'),('mount_pilot',2.5,'M3 tube end pilot / calibrate'),('mount_clear',3.3,'M3 housing clearance'),('mount_depth',6.,'Blind pilot depth in tube end'),('mount_head',6.3,'Countersunk screw head diameter'),('mount_head_depth',1.7,'Countersink depth in housing floor'),
 ('wall_t',6.,'Wall flange thickness'),('wall_h',48.,'Wall flange height'),('wall_width',76.,'Wall flange width'),('wall_inset',9.,'Wall screw inset from flange edge'),('wall_screw',5.2,'Wall screw clearance'),('wall_head',10.5,'Wall screw head recess'),('wall_head_depth',2.5,'Wall screw recess depth'),('tube_root_d',36.,'Tube outside diameter at wall face'),('tube_tip_d',28.,'Tube outside diameter at housing floor center'),('tube_wall',3.5,'Radial tube wall thickness'),('tube_rise',20.,'Tube axis rise from horizontal'),('tube_end_t',8.,'Closed end thickness normal to housing floor'),

]

DEFAULTS={k:v for k,v,_ in SPEC}

def build(overrides=None, backend='freecad', thorough=False):
    P=dict(DEFAULTS)
    if overrides:
        unknown=set(overrides)-set(P)
        if unknown: raise ValueError('Unknown parameter: '+str(unknown))
        P.update({k:float(v) for k,v in overrides.items()})
    P['cap_z']=P['pcb_z']+P['cap_rest_pcb']
    P['roof_under']=P['cap_z']+P['lip_height']
    def profile(z):
        return tuple(P['cap_base_'+k]+(P['cap_top_'+k]-P['cap_base_'+k])*z/P['cap_h'] for k in ('w','l'))
    aw,al=(v+2*P['key_clearance'] for v in profile(P['lip_height']))
    P['opening_w'],P['opening_l']=aw,al
    FC=backend=='freecad'
    if FC:
        import FreeCAD as App, Part
        V=App.Vector
    elif backend=='cadquery':
        import cadquery as cq
        V=cq.Vector
    else: raise ValueError('Unknown backend')
    L,W=P['L'],P['W']; A=P['angle']; a=math.radians(A); s,c=math.sin(a),math.cos(a)
    H=P['cap_z']+P['cap_h']; D=P['tv_depth']+P['extra']+(P['key_y']-W/2)*c-H*s
    # Local X along keys, +Y towards wall/high edge, +Z out of key face.
    # Global wall Y=0, room Y<0. Normal (0,-sin A,cos A).
    def pos(x,y,z): return (x,-D+(y-W/2)*c-z*s,(y-W/2)*s+z*c)
    def box(x,y,z,l,w,h):
        return Part.makeBox(l,w,h,V(x,y,z)) if FC else cq.Solid.makeBox(l,w,h,V(x,y,z))
    def cyl(x,y,z,d,h,axis=(0,0,1)):
        return Part.makeCylinder(d/2,h,V(x,y,z),V(*axis)) if FC else cq.Solid.makeCylinder(d/2,h,V(x,y,z),V(*axis))
    def cone(x,y,z,d1,d2,h,axis=(0,0,1)):
        return Part.makeCone(d1/2,d2/2,h,V(x,y,z),V(*axis)) if FC else cq.Solid.makeCone(d1/2,d2/2,h,V(x,y,z),V(*axis))
    def clean(o): return o.removeSplitter() if FC else o.clean()
    def fuse(*o):
        v=o[0]
        for q in o[1:]: v=v.fuse(q)
        return clean(v)
    def cut(o,*tools):
        for t in tools: o=o.cut(t)
        return clean(o)
    def roundbox(x,y,z,l,w,h,r):
        return fuse(box(x+r,y,z,l-2*r,w,h),box(x,y+r,z,l,w-2*r,h),*[cyl(xx,yy,z,2*r,h) for xx in (x+r,x+l-r) for yy in (y+r,y+w-r)])
    def wire(pts):
        return Part.makePolygon([V(*p) for p in pts+[pts[0]]]) if FC else cq.Wire.makePolygon([V(*p) for p in pts],close=True)
    def extrude(pts,direction):
        w=wire(pts)
        return Part.Face(w).extrude(V(*direction)) if FC else cq.Solid.extrudeLinear(w,[],V(*direction))
    def loft(sections):
        ws=[wire([(-q/2,-q/2,z),(q/2,-q/2,z),(q/2,q/2,z),(-q/2,q/2,z)]) for q,z in sections]
        return Part.makeLoft(ws,True,True) if FC else cq.Solid.makeLoft(ws,True)
    def rectloft(sections):
        ws=[wire([(-u/2,-v/2,z),(u/2,-v/2,z),(u/2,v/2,z),(-u/2,v/2,z)]) for u,v,z in sections]
        return Part.makeLoft(ws,True,True) if FC else cq.Solid.makeLoft(ws,True)
    def rounded_rectloft(sections,r):
        ws=[]
        for u,v,z in sections:
            b=roundbox(-u/2,-v/2,z,u,v,.2,r)
            fs=b.Faces if FC else b.Faces()
            face=min(fs,key=lambda f:(f.CenterOfMass.z if FC else f.Center().z))
            ws.append(face.OuterWire if FC else face.outerWire())
        return Part.makeLoft(ws,True,True) if FC else cq.Solid.makeLoft(ws,True)
    def shift(o,p):
        if FC: o=o.copy(); o.translate(V(*p)); return o
        return o.translate(p)
    def rotate(o,axis,ang):
        if FC: o=o.copy(); o.rotate(V(0,0,0),V(*axis),ang); return o
        return o.rotate((0,0,0),axis,ang)
    def pose(o): return shift(rotate(o,(1,0,0),A),pos(0,0,0))
    def volume(o): return o.Volume if FC else o.Volume()
    def common(a,b): return a.common(b) if FC else a.intersect(b)
    def check(o): return o.isValid() and len(o.Solids if FC else o.Solids())==1

    def require(cond,msg):
     if not cond: raise ValueError(msg)
    require(all(math.isfinite(v) for v in P.values()),'Non-finite parameter')
    require(15<=A<=30 and D>45,'Tilt 15..30 deg and sufficient reach required')
    require(0<P['floor']<P['body_h']<P['roof_under'],'Invalid housing heights')
    require(0<P['cap_top_w']<aw<P['cap_base_w']<P['pitch'] and 0<P['cap_top_l']<al<P['cap_base_l']<W,'Taper clearance / retention invalid')
    require(0<P['lip_height']<P['cap_h'] and P['key_clearance']>0 and 0<P['hole_radius']<min(aw,al)/2,'Invalid lip dimensions')
    require(P['cap_z']-P['travel']>=P['body_h'],'Cap hits housing at full travel')
    require(P['cap_z']+P['cap_h']-P['travel']>P['roof_under']+P['roof_t'],'Key disappears under cover')
    require(P['pcb_z']-P['pcb_under']>=P['floor'],'Insufficient underside component clearance')
    require(P['pcb_x']>P['wall'] and P['pcb_y']>P['wall'] and P['pcb_x']+P['pcb_l']<L-P['wall'] and P['pcb_y']+P['pcb_w']<W-P['wall'],'PCB outside housing cavity')
    require(P['socket_mode'] in (0,1,2,3) and 0<P['socket_depth']<P['cap_boss_reach']-P['cap_top_skin'],'Socket option/depth invalid')
    require(0<P['mount_depth']<P['tube_end_t']-.5 and 0<P['mount_head_depth']<P['floor']-.5,'Mount pilot / countersink invalid')
    require(P['wall_head_depth']<P['wall_t'] and P['cover_head_depth']<P['roof_t'],'Head recess too deep')
    w=P['wall']; f=P['floor']; bh=P['body_h']; ku=P['roof_under']; kt=ku+P['roof_t']; rr=P['corner']; cb=P['cap_z']; tr=P['travel']; pz=P['pcb_z']; pt=P['pcb_t']; ky=P['key_y']; keys=[P['key_x0']+i*P['pitch'] for i in range(4)]
    peg=[(P['p%dx'%i],P['p%dy'%i]) for i in range(1,5)]
    e=P['cover_edge']; corners=[(x,y) for x in (e,L-e) for y in (e,W-e)]
    mounts=[(x,W/2) for x in (L/2-P['mount_spacing']/2,L/2+P['mount_spacing']/2)]
    require(all(P['pcb_x']+P['pcb_hole']/2<x<P['pcb_x']+P['pcb_l']-P['pcb_hole']/2 and P['pcb_y']+P['pcb_hole']/2<y<P['pcb_y']+P['pcb_w']-P['pcb_hole']/2 for x,y in peg),'PCB hole outside PCB')
    require(all(P['pcb_x']+P['switch_w']/2<x<P['pcb_x']+P['pcb_l']-P['switch_w']/2 for x in keys) and P['pcb_y']+P['switch_w']/2<ky<P['pcb_y']+P['pcb_w']-P['switch_w']/2,'Switch envelope outside PCB')
    require(0<P['arrow_depth']<P['cap_top_skin']<P['cap_boss_reach']<P['cap_h'],'Invalid cap roof / boss / engraving')
    require(0<P['cap_wall']<min(P['cap_top_w'],P['cap_top_l'])/2,'Invalid cap wall')
    require(P['cap_boss_d']<min(profile(P['cap_h']-P['cap_top_skin']))-2*P['cap_wall'],'Boss too wide for cavity')
    require(P['socket_span']+P['socket_entry']<P['cap_boss_d'] and 0<P['socket_width']<=P['socket_span'],'Invalid socket width')
    require(0<P['cap_round']<min(P['cap_top_w'],P['cap_top_l'])/2-P['cap_wall'] and 0<P['cap_dish']<P['cap_top_skin']-P['arrow_depth']-1.,'Invalid dish / corner / remaining roof')
    stem_top=pz+pt+P['switch_h']+P['stem_h']; boss_bottom=P['cap_h']-P['cap_boss_reach']
    axial_gap=cb+boss_bottom+P['socket_depth']-stem_top
    if P['socket_mode']==1:
        require(abs(axial_gap)<1e-5,'Align cap_boss_reach with stem top (socket ceiling)')
        require(P['socket_span']>=P['stem_w'] and P['socket_width']>=P['stem_arm'] and P['socket_depth']<=P['stem_h'],'Nominal cross does not fit')
        require(P['switch_well_d']>P['cap_boss_d'] and P['switch_well_depth']>=P['travel']-P['stem_h']+P['socket_depth'],'Required guide clearance is insufficient')
    # Housing: tray, integral screw posts, no separate switch plate.
    body=cut(roundbox(0,0,0,L,W,bh,rr),roundbox(w,w,f,L-2*w,W-2*w,bh-f+.1,1.))
    body=fuse(body,*[cyl(x,y,f-.1,P['cover_boss'],bh-f+.1) for x,y in corners],*[cyl(x,y,f-.1,P['pcb_post'],pz-f+.1) for x,y in peg])
    body=cut(body,*[cyl(x,y,bh-6,P['cover_pilot'],6.1) for x,y in corners],*[cyl(x,y,f+.4,P['pcb_pilot'],pz-f-.3) for x,y in peg],*[cyl(x,y,-.1,P['mount_clear'],f+.2) for x,y in mounts],*[cone(x,y,f-P['mount_head_depth'],P['mount_clear'],P['mount_head'],P['mount_head_depth']) for x,y in mounts],box(P['usb_x']-P['usb_w']/2,-.1,P['usb_z'],P['usb_w'],w+.2,P['usb_h']))
    # Cover: four captive openings, screw sleeves to the split face.
    cover=cut(roundbox(0,0,bh,L,W,kt-bh,rr),roundbox(w,w,bh-.1,L-2*w,W-2*w,ku-bh+.1,1.))
    cover=fuse(cover,*[cyl(x,y,bh,P['cover_boss'],ku-bh+.1) for x,y in corners])
    cover=cut(cover,*[roundbox(x-aw/2,ky-al/2,ku-.1,aw,al,P['roof_t']+.2,P['hole_radius']) for x in keys],*[cyl(x,y,bh-.1,P['cover_clear'],kt-bh+.2) for x,y in corners],*[cyl(x,y,kt-P['cover_head_depth'],P['cover_head'],P['cover_head_depth']+.1) for x,y in corners])
    # External cap envelope from supplied archive model.py: linear rectangular taper.
    # Cavity, optional socket and arrow engraving are new prototype details, not recovered from the source.
    arrow=[(-5,-1.15),(.9,-1.15),(.9,-3.2),(5.4,0),(.9,3.2),(.9,1.15),(-5,1.15)]
    caps=[]
    for name,ang in [('Left',180),('Up',90),('Down',-90),('Right',0)]:
     h=P['cap_h']; boss_bottom=h-P['cap_boss_reach']; skin=P['cap_top_skin']; tcap=P['cap_wall']
     outer=rounded_rectloft([(*profile(0),0),(*profile(h),h)],P['cap_round'])
     def inner(z): return tuple(v-2*tcap for v in profile(z))
     sh=cut(outer,rectloft([(*inner(-.1),-.1),(*inner(h-skin),h-skin)]))
     sh=fuse(sh,cyl(0,0,boss_bottom,P['cap_boss_d'],h-skin+.1-boss_bottom))
     m=P['socket_mode']; span=P['socket_span']; sw=P['socket_width']; dep=P['socket_depth']
     if m==1:
        sh=cut(sh,box(-span/2,-sw/2,boss_bottom-.1,span,sw,dep+.1),box(-sw/2,-span/2,boss_bottom-.1,sw,span,dep+.1))
        en=P['socket_entry']; es=span+en; ew=sw+en
        sh=cut(sh,box(-es/2,-ew/2,boss_bottom-.1,es,ew,.5),box(-ew/2,-es/2,boss_bottom-.1,ew,es,.5))
     if m==2: sh=cut(sh,box(-span/2,-sw/2,boss_bottom-.1,span,sw,dep+.1))
     if m==3: sh=cut(sh,cyl(0,0,boss_bottom-.1,span,dep+.1))
     dish=P['cap_dish']; radius=((P['cap_top_w']/2)**2+dish**2)/(2*dish); zc=h+radius-dish
     sh=cut(sh,cyl(0,-20,zc,2*radius,40,(0,1,0)))
     ar=math.radians(ang); require(min(P['cap_top_w'],P['cap_top_l'])>11.4,'Arrow does not fit cap top')
     tool=extrude([(x*math.cos(ar)-y*math.sin(ar),x*math.sin(ar)+y*math.cos(ar),h-dish-P['arrow_depth']-.2) for x,y in arrow],(0,0,dish+P['arrow_depth']+1.))
     sh=cut(sh,common(tool,cyl(0,-20,zc-P['arrow_depth'],2*radius,40,(0,1,0))))
     caps.append((name,sh))
    # PCB reference: rectangular outline, holes and approximate USB-C shell under front edge.
    px,py,pl,pw=P['pcb_x'],P['pcb_y'],P['pcb_l'],P['pcb_w']
    pcb=cut(box(px,py,pz,pl,pw,pt),*[cyl(x,y,pz-.1,P['pcb_hole'],pt+.2) for x,y in peg])
    usb=box(P['usb_x']-P['usb_conn_w']/2,py-1.5,P['usb_conn_top']-P['usb_conn_h'],P['usb_conn_w'],P['usb_conn_len'],P['usb_conn_h'])
    # Reference MX flange and sloped upper shell; central recess is a required
    # clearance hypothesis, NOT a measured Outemu internal shape.
    sw=P['switch_w']; sh=P['switch_h']; basez=pz+pt
    switch_ref=fuse(box(-sw/2+.8,-sw/2+.8,0,sw-1.6,sw-1.6,5.1),box(-sw/2,-sw/2,5,sw,sw,1.5),rectloft([(sw-1.2,sw-1.2,6.4),(10.,10.,sh)]))
    switch_ref=cut(switch_ref,cyl(0,0,sh-P['switch_well_depth'],P['switch_well_d'],P['switch_well_depth']+.1))
    switches=[(str(i+1),shift(switch_ref,(x,ky,basez))) for i,x in enumerate(keys)]
    span=P['stem_w']; arm=P['stem_arm']; zh=P['stem_h']
    stem_ref=fuse(box(-span/2,-arm/2,0,span,arm,zh),box(-arm/2,-span/2,0,arm,span,zh))
    stems=[(str(i+1),shift(stem_ref,(x,ky,basez+sh))) for i,x in enumerate(keys)]
    # R8: straight tapered hollow circular tube, oblique end cut exactly
    # at local housing Z=0. No saddle. Two screws enter from inside housing.
    wt,wh,ww=P['wall_t'],P['wall_h'],P['wall_width']
    dr,dt,tw=P['tube_root_d'],P['tube_tip_d'],P['tube_wall']
    beta=math.radians(P['tube_rise']); cbeta,sbeta=math.cos(beta),math.sin(beta)
    require(5<=P['tube_rise']<=45 and 0<dt<=dr and 2*tw+5<dt,'Tube dimensions / rise invalid')
    require(0<P['mount_spacing'] and P['mount_spacing']+P['mount_head']+2<dt,'Central screws do not fit tube end')
    require(ww>2*P['wall_inset']+dr+P['wall_head']+3 and wh>dr/cbeta+4,'Wall flange / screw access invalid')
    axis=(0,-cbeta,sbeta)
    tip=pos(L/2,W/2,0); root=(L/2,-wt,tip[2]-(D-wt)*math.tan(beta))
    length=(D-wt)/cbeta
    require(length>40,'Tube too short')
    slope=(dt-dr)/length
    def taper(start,end,offset):
        pp=tuple(root[i]+axis[i]*start for i in range(3))
        return cone(*pp,dr+slope*start-2*offset,dr+slope*end-2*offset,end-start,axis)
    ext=max(dr,dt)+wt+10
    outer=taper(-ext,length+ext,0)
    inner=taper(-ext,length+ext,tw)
    big=1000.
    wallcut=box(-big,0,-big,2*big,big,2*big)
    facecut=pose(box(-big,-big,0,2*big,2*big,big))
    innercut=pose(box(-big,-big,-P['tube_end_t'],2*big,2*big,big))
    outer=cut(outer,wallcut,facecut)
    inner=cut(inner,wallcut,innercut)
    zc=root[2]-wt*math.tan(beta)
    wall=rotate(roundbox((L-ww)/2,zc-wh/2,0,ww,wh,wt,7.),(1,0,0),90)
    for x in (L/2-ww/2+P['wall_inset'],L/2+ww/2-P['wall_inset']):
        wall=cut(wall,cyl(x,-wt-.1,zc,P['wall_screw'],wt+.2,(0,1,0)),cyl(x,-wt-.1,zc,P['wall_head'],P['wall_head_depth']+.1,(0,1,0)))
    mount=cut(fuse(wall,outer),inner)
    footprint=common(outer,pose(box(-big,-big,-.05,2*big,2*big,.05)))
    contact_area=volume(footprint)/.05
    outside=cut(footprint,pose(roundbox(0,0,-.1,L,W,.2,rr)))
    require(volume(outside)<1e-5,'Tube end overhangs housing floor; reduce diameter or increase rise')
    for x,y in mounts:
        solid_margin=pose(cyl(x,y,-P['mount_depth'],P['mount_pilot']+3,P['mount_depth']))
        require(abs(volume(common(mount,solid_margin))-volume(solid_margin))<1e-4,'Pilot lacks surrounding solid material')
        mount=cut(mount,pose(cyl(x,y,-P['mount_depth'],P['mount_pilot'],P['mount_depth']+.1)))
    for x in (L/2-ww/2+P['wall_inset'],L/2+ww/2-P['wall_inset']):
        driver=cyl(x,-wt-.2,zc,P['wall_head'],length,(0,-1,0))
        require(volume(common(mount,driver))<1e-4,'Wall screw driver blocked by tube')
    parts=[('01_WallMount',mount,(.32,.35,.40)),('02_Housing',body,(.40,.44,.49)),('03_Cover',cover,(.27,.30,.35))]+[('Keycap_'+n,o,(.12,.14,.17)) for n,o in caps]
    assembled=[('WallMount',mount,parts[0][2]),('Housing',pose(body),parts[1][2]),('Cover',pose(cover),parts[2][2])]+[(n,pose(shift(o,(x,ky,cb))),(.12,.14,.17)) for (n,o),x in zip(caps,keys)]
    refs_local=[('PCB_ESTIMATE',pcb,(.12,.48,.23)),('USB_ESTIMATE',usb,(.65,.68,.73))]+[('Switch_'+n,o,(.72,.75,.78)) for n,o in switches]+[('Stem_'+n,o,(.75,.15,.15)) for n,o in stems]
    refs=[(n,pose(o),col) for n,o,col in refs_local]
    checks=[]
    def nohit(n,o,q):
     v=volume(common(o,q)); checks.append((n,v)); require(v<1e-4,'Collision '+n+' '+str(v))
    for n,o,_ in parts+refs_local: require(check(o),'Invalid or multi-solid '+n)
    for i,(n,o,_) in enumerate(assembled):
     for m,q,_ in assembled[i+1:]: nohit(n+' / '+m,o,q)
    for n,o,_ in refs_local:
     for m,q in [('Housing',body),('Cover',cover)]: nohit(n+' / '+m,o,q)
    for (n,o),x in zip(caps,keys):
     for dz in ([-tr*i/8 for i in range(9)] if thorough else (0,-tr/2,-tr)):
      q=shift(o,(x,ky,cb+dz))
      for m,solid in [('Housing',body),('Cover',cover),('PCB',pcb)]+switches: nohit(n+' travel '+str(dz)+' / '+m,q,solid)
      if P['socket_mode']==1:
       st=shift(stems[keys.index(x)][1],(0,0,dz))
       nohit(n+' travel '+str(dz)+' / coupled cross',q,st)
       nohit(n+' travel '+str(dz)+' / guide envelope',st,switches[keys.index(x)][1])
     # Positive overlap on extraction is intended: retaining aperture.
     v=volume(common(shift(o,(x,ky,ku)),cover)); checks.append((n+' pull blocked (expected >0)',v)); require(v>1.,'No captive retention '+n)

    return dict(params=P, parts=parts, assembled=assembled, refs_local=refs_local, refs=refs, checks=checks, key_depth=D-(P['key_y']-W/2)*c+H*s, normal=(0,-s,c), wall_volume=volume(mount), contact_area=contact_area, tube_length=length, shift=shift, rotate=rotate, pose=pose, pos=pos, box=box, stem_gap=axial_gap)
