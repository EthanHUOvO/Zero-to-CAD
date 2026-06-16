from pathlib import Path
import math
import cadquery as cq
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def create_cadquery_model():
    base = cq.Workplane("XY").box(60, 35, 6)
    vertical = cq.Workplane("XY").box(60, 6, 35).translate((0, 14.5, 17.5))
    rib1 = cq.Workplane("XY").box(8, 20, 25).translate((-18, 5, 12.5))
    rib2 = cq.Workplane("XY").box(8, 20, 25).translate((18, 5, 12.5))
    boss1 = cq.Workplane("XY").circle(6).extrude(5).translate((-18, 0, 3))
    boss2 = cq.Workplane("XY").circle(6).extrude(5).translate((18, 0, 3))
    result = base.union(vertical).union(rib1).union(rib2).union(boss1).union(boss2)
    result = result.faces(">Z").workplane().pushPoints([(-18, 0), (18, 0)]).hole(5)
    return result


def cuboid_faces(origin, size):
    x, y, z = origin
    dx, dy, dz = size
    p = [(x,y,z),(x+dx,y,z),(x+dx,y+dy,z),(x,y+dy,z),(x,y,z+dz),(x+dx,y,z+dz),(x+dx,y+dy,z+dz),(x,y+dy,z+dz)]
    return [[p[0],p[1],p[2],p[3]],[p[4],p[5],p[6],p[7]],[p[0],p[1],p[5],p[4]],[p[2],p[3],p[7],p[6]],[p[1],p[2],p[6],p[5]],[p[0],p[3],p[7],p[4]]]


def cylinder_faces(cx, cy, z0, radius, height, segments=40):
    bottom, top = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        bottom.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z0))
        top.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z0 + height))
    faces = [bottom, top]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append([bottom[i], bottom[j], top[j], top[i]])
    return faces


def add_poly(ax, faces, color=(0.72,0.72,0.72,1), edge=(0.1,0.1,0.1,1)):
    ax.add_collection3d(Poly3DCollection(faces, facecolor=color, edgecolor=edge, linewidths=0.7))


def add_render_model(ax):
    for origin, size in [((-30,-17.5,0),(60,35,6)),((-30,11.5,6),(60,6,35)),((-22,-6,6),(8,20,25)),((14,-6,6),(8,20,25))]:
        add_poly(ax, cuboid_faces(origin, size))
    add_poly(ax, cylinder_faces(-18,0,6,6,5), color=(0.65,0.65,0.65,1))
    add_poly(ax, cylinder_faces(18,0,6,6,5), color=(0.65,0.65,0.65,1))
    add_poly(ax, cylinder_faces(-18,0,11.2,2.8,0.2), color=(0.05,0.05,0.05,1))
    add_poly(ax, cylinder_faces(18,0,11.2,2.8,0.2), color=(0.05,0.05,0.05,1))


def render_view(out_path, elev, azim):
    fig = plt.figure(figsize=(5.12,5.12), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    add_render_model(ax)
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlim(-38,38); ax.set_ylim(-30,30); ax.set_zlim(0,48)
    ax.set_box_aspect((1.4,1.1,0.9))
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout(pad=0)
    plt.savefig(out_path, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    outdir = Path("./examples/part_002")
    view_dir = outdir / "views"
    view_dir.mkdir(parents=True, exist_ok=True)
    result = create_cadquery_model()
    cq.exporters.export(result, str(outdir / "part_002_gt.step"))
    cq.exporters.export(result, str(outdir / "part_002_gt.stl"))
    views = [(20,0),(20,180),(20,90),(20,-90),(90,0),(-60,0),(30,45),(30,135)]
    for i, (elev, azim) in enumerate(views):
        p = view_dir / f"view_{i}.png"
        render_view(p, elev, azim)
        print("saved", p)


if __name__ == "__main__":
    main()
