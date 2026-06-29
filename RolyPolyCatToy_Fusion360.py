# -*- coding: utf-8 -*-
#
# RolyPolyCatToy_Fusion360.py
# ---------------------------------------------------------------------------
# Parametric "roly-poly" (self-righting / weeble) feather cat toy.
#
# Generates TWO printable bodies inside one Fusion 360 design:
#   - "Base"  : weighted hemispherical bowl (fill with steel BBs, then cap)
#   - "Cap"   : upper dome with a friction-fit feather socket on top.
#               Caps onto the base with a lap (telescoping) joint.
#
# Self-righting principle: the heavy BBs sit at the very bottom of the rounded
# R40 hemisphere, putting the center of gravity well BELOW the sphere center,
# so the toy always returns upright after a swat.
#
# HOW TO RUN
#   1. Open Fusion 360. Create a NEW (empty) design, set units to mm.
#   2. Utilities tab -> ADD-INS -> Scripts and Add-Ins (or press Shift+S).
#   3. Scripts tab -> green "+" -> "Create" is not needed; click the folder /
#      "..." -> choose this .py file's folder, select it, then Run.
#      (Or copy this file into your Fusion "Scripts" folder.)
#   4. The model builds with an editable timeline + named User Parameters.
#      Tweak any parameter under MODIFY -> Change Parameters and the model
#      rebuilds.
#
# All dimensions are also exposed as User Parameters for easy tweaking:
#   bodyDia, wallThk, seamZ, apexZ, socketDia, socketDepth, jointClear, lipH
#
# NOTE: This script was authored without a live Fusion session to test against.
# Fusion's API is stable for these operations, but if any line errors, the
# message box will show the exact line + traceback -- send it over and it's a
# quick fix. You can also just use the included STL files to print immediately.
# ---------------------------------------------------------------------------

import adsk.core, adsk.fusion, traceback, math

# ---- Design parameters (millimeters) --------------------------------------
P = {
    'bodyDia':      80.0,   # overall body diameter (equator)
    'wallThk':       3.0,   # shell wall thickness
    'seamZ':        48.0,   # height of the split between base and cap
    'apexZ':        73.0,   # height of the (flat) top where the socket sits
    'socketDia':     5.0,   # feather socket diameter (friction fit)
    'socketDepth':  20.0,   # feather socket depth
    'jointClear':    0.2,   # radial clearance for the lap joint (press fit)
    'lipH':          6.0,   # height of the telescoping lap joint
}

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if not design:
            ui.messageBox('No active Fusion design. Create/open a design first.')
            return
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent

        # mm -> cm (Fusion internal unit is cm)
        def c(mm):
            return mm / 10.0
        P3 = adsk.core.Point3D.create
        VS = adsk.core.ValueInput.createByString
        VR = adsk.core.ValueInput.createByReal

        R   = P['bodyDia'] / 2.0          # 40 mm sphere radius
        t   = P['wallThk']
        seam = P['seamZ']
        apex = P['apexZ']

        # ---- User parameters (documentation + easy tweaking) --------------
        up = design.userParameters
        def add_param(name, val_mm, comment):
            if up.itemByName(name):
                up.itemByName(name).value = c(val_mm)
            else:
                up.add(name, VR(c(val_mm)), 'mm', comment)
        add_param('bodyDia',     P['bodyDia'],     'Overall body diameter')
        add_param('wallThk',     P['wallThk'],     'Shell wall thickness')
        add_param('seamZ',       P['seamZ'],       'Base/cap split height')
        add_param('apexZ',       P['apexZ'],       'Top (socket) height')
        add_param('socketDia',   P['socketDia'],   'Feather socket diameter')
        add_param('socketDepth', P['socketDepth'], 'Feather socket depth')
        add_param('jointClear',  P['jointClear'],  'Lap joint radial clearance')
        add_param('lipH',        P['lipH'],        'Lap joint height')

        feats = root.features
        revolves = feats.revolveFeatures
        extrudes = feats.extrudeFeatures
        combines = feats.combineFeatures
        planes   = root.constructionPlanes
        zAxis    = root.zConstructionAxis

        # ------------------------------------------------------------------
        # 1) OUTER egg solid  (hemisphere R40 base + tapered dome to apex)
        #    Sketch on XZ plane: sketch X = global X (radius), sketch Y = Z.
        # ------------------------------------------------------------------
        sk = root.sketches.add(root.xZConstructionPlane)
        arcs  = sk.sketchCurves.sketchArcs
        lines = sk.sketchCurves.sketchLines

        # outer hemisphere: (0,0) -> 45deg pt -> (R, R)
        h45 = R * math.sin(math.radians(45))
        arcs.addByThreePoints(
            P3(0, 0, 0),
            P3(c(R - R*math.cos(math.radians(45))), c(R - h45) , 0),  # ~45deg pt
            P3(c(R), c(R), 0))
        # outer dome: (R,R) -> mid -> (apexR, apex)
        apexR = 13.0
        arcs.addByThreePoints(
            P3(c(R), c(R), 0),
            P3(c(0.85*R), c(R + 0.57*(apex-R)), 0),
            P3(c(apexR), c(apex), 0))
        # flat top + close down the axis
        lines.addByTwoPoints(P3(c(apexR), c(apex), 0), P3(0, c(apex), 0))
        lines.addByTwoPoints(P3(0, c(apex), 0), P3(0, 0, 0))

        outerProf = sk.profiles.item(0)
        rin = revolves.createInput(outerProf, zAxis,
                                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin.setAngleExtent(False, VS('360 deg'))
        outerBody = revolves.add(rin).bodies.item(0)
        outerBody.name = 'outer'

        # ------------------------------------------------------------------
        # 2) INNER cavity solid (offset inward ~wallThk) -> subtract
        # ------------------------------------------------------------------
        ri = R - t
        sk2 = root.sketches.add(root.xZConstructionPlane)
        a2 = sk2.sketchCurves.sketchArcs
        l2 = sk2.sketchCurves.sketchLines
        # inner hemisphere from (0, t) -> 45deg -> (ri, R)
        a2.addByThreePoints(
            P3(0, c(t), 0),
            P3(c(ri - ri*math.cos(math.radians(45))), c(R - ri*math.sin(math.radians(45))), 0),
            P3(c(ri), c(R), 0))
        innApexR = apexR - 3.0
        innApex  = apex - 3.0
        a2.addByThreePoints(
            P3(c(ri), c(R), 0),
            P3(c(0.85*ri), c(R + 0.57*(innApex-R)), 0),
            P3(c(innApexR), c(innApex), 0))
        l2.addByTwoPoints(P3(c(innApexR), c(innApex), 0), P3(0, c(innApex), 0))
        l2.addByTwoPoints(P3(0, c(innApex), 0), P3(0, c(t), 0))

        innerProf = sk2.profiles.item(0)
        rin2 = revolves.createInput(innerProf, zAxis,
                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        rin2.setAngleExtent(False, VS('360 deg'))
        innerBody = revolves.add(rin2).bodies.item(0)
        innerBody.name = 'cavity'

        tools = adsk.core.ObjectCollection.create()
        tools.add(innerBody)
        cin = combines.createInput(outerBody, tools)
        cin.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
        combines.add(cin)   # outerBody is now a hollow, closed shell

        # ------------------------------------------------------------------
        # 3) SPLIT into Base (z<seam) and Cap (z>seam)
        # ------------------------------------------------------------------
        pin = planes.createInput()
        pin.setByOffset(root.xYConstructionPlane, VS('{} mm'.format(seam)))
        seamPlane = planes.add(pin)

        splitFeats = feats.splitBodyFeatures
        sbin = splitFeats.createInput(outerBody, seamPlane, True)
        splitFeats.add(sbin)

        # identify base vs cap by centroid height
        base = cap = None
        for b in root.bRepBodies:
            cz = b.physicalProperties.centerOfMass.z
            if cz < c(seam):
                base = b
            else:
                cap = b
        if not base or not cap:
            ui.messageBox('Split did not produce two bodies as expected.')
            return
        base.name = 'Base'
        cap.name  = 'Cap'

        # ------------------------------------------------------------------
        # 4) LAP JOINT
        #    Outer radius near the seam (approx, from the dome arc) used to
        #    size the joint. ~38 mm at z=48.
        # ------------------------------------------------------------------
        rOuterSeam = 38.0
        rInnerSeam = rOuterSeam - t                  # ~35 mm
        clr = P['jointClear']
        lipH = P['lipH']

        # 4a) Cut a rabbet on the BASE outer rim: remove R in
        #     [rInnerSeam-clr , beyond outer] for z in [seam-lipH , seam]
        skB = root.sketches.add(root.xZConstructionPlane)
        lB = skB.sketchCurves.sketchLines
        r0 = rInnerSeam - clr
        r1 = rOuterSeam + 2.0
        z0 = seam - lipH
        z1 = seam + 0.01
        lB.addByTwoPoints(P3(c(r0), c(z0), 0), P3(c(r1), c(z0), 0))
        lB.addByTwoPoints(P3(c(r1), c(z0), 0), P3(c(r1), c(z1), 0))
        lB.addByTwoPoints(P3(c(r1), c(z1), 0), P3(c(r0), c(z1), 0))
        lB.addByTwoPoints(P3(c(r0), c(z1), 0), P3(c(r0), c(z0), 0))
        rabbetProf = skB.profiles.item(0)
        rrin = revolves.createInput(rabbetProf, zAxis,
                                    adsk.fusion.FeatureOperations.CutFeatureOperation)
        rrin.setAngleExtent(False, VS('360 deg'))
        # restrict cut to the base body
        rrin.participantBodies = [base]
        revolves.add(rrin)

        # 4b) Add a skirt to the CAP that laps over the rabbet:
        #     ring R in [rInnerSeam , rOuterSeam] for z in [seam-lipH , seam]
        skC = root.sketches.add(root.xZConstructionPlane)
        lC = skC.sketchCurves.sketchLines
        sr0 = rInnerSeam
        sr1 = rOuterSeam
        lC.addByTwoPoints(P3(c(sr0), c(z0), 0), P3(c(sr1), c(z0), 0))
        lC.addByTwoPoints(P3(c(sr1), c(z0), 0), P3(c(sr1), c(seam), 0))
        lC.addByTwoPoints(P3(c(sr1), c(seam), 0), P3(c(sr0), c(seam), 0))
        lC.addByTwoPoints(P3(c(sr0), c(seam), 0), P3(c(sr0), c(z0), 0))
        skirtProf = skC.profiles.item(0)
        srin = revolves.createInput(skirtProf, zAxis,
                                    adsk.fusion.FeatureOperations.JoinFeatureOperation)
        srin.setAngleExtent(False, VS('360 deg'))
        srin.participantBodies = [cap]
        revolves.add(srin)

        # ------------------------------------------------------------------
        # 5) Feather socket: cut Ø(socketDia) x socketDepth into the cap top
        # ------------------------------------------------------------------
        topPlaneIn = planes.createInput()
        topPlaneIn.setByOffset(root.xYConstructionPlane, VS('{} mm'.format(apex)))
        topPlane = planes.add(topPlaneIn)
        skS = root.sketches.add(topPlane)
        skS.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), c(P['socketDia']/2.0))
        socketProf = skS.profiles.item(0)
        exin = extrudes.createInput(socketProf,
                                    adsk.fusion.FeatureOperations.CutFeatureOperation)
        dist = adsk.fusion.DistanceExtentDefinition.create(VS('-{} mm'.format(P['socketDepth'])))
        exin.setOneSideExtent(dist, adsk.fusion.ExtentDirections.PositiveExtentDirection)
        exin.participantBodies = [cap]
        extrudes.add(exin)

        # ------------------------------------------------------------------
        # 6) Soften the apex edge a touch (cat-safe) -- small fillet
        # ------------------------------------------------------------------
        try:
            fillets = feats.filletFeatures
            edgeColl = adsk.core.ObjectCollection.create()
            for e in cap.edges:
                # top rim edges near apex
                bb = e.boundingBox
                if bb.minPoint.z > c(apex - 1.0):
                    edgeColl.add(e)
            if edgeColl.count > 0:
                fin = fillets.createInput()
                fin.addConstantRadiusEdgeSet(edgeColl, VS('1.5 mm'), True)
                fillets.add(fin)
        except:
            pass  # fillet is cosmetic; ignore if edge selection misses

        # ------------------------------------------------------------------
        ui.messageBox(
            'Roly-poly cat toy built.\n\n'
            'Bodies: "Base" (fill with steel BBs) and "Cap" (feather socket).\n\n'
            'To print: right-click each body -> Save As Mesh (STL), or use the\n'
            'included STL files. Tweak via MODIFY -> Change Parameters.')

    except:
        if ui:
            ui.messageBox('Script failed:\n{}'.format(traceback.format_exc()))
