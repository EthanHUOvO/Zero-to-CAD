from pathlib import Path
import math
import cadquery as cq
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def create_cadquery_model():
    base = cq.Workplane("XY").circle(28).extrude(6)
    base = base.faces(">Z").workplane().hole(10)
    bolt_points = [(18*math.cos(math.radians(a)), 18*math.sin(math.radians(a))) for a in [0,90,180,270]]
    base = base.faces(">Z").workplane().pushPoints(bolt_points).hole(4)
    block = cq.Workplane("XY").box(24, 14, 28).translate((0,0,20))
    boss = cq.Workplane("XY").circle(8).extrude(10).translate((0,0,34))
    boss = boss.faces(">Z").workplane().hole(4)
    rib_left = cq.Workplane("XY").box(6,20,22).translate((-15,0,17))
    rib_right = cq.Workplane("XY").box(6,20,22).translate((15,0,17))
    return base.union(block).union(boss).union(rib_left).union(rib_right)


def cuboid_faces(origin, size):
    x,y,z = origin; dx,dy,dz = size
    p = [(x,y,z),(x+dx,y,z),(x+dx,y+dy,z),(x,y+dy,z),(x,y,z+dz),(x+dx,y,z+dz),(x+dx,y+dy,z+dz),(x,y+dy,z+dz)]
    return [[p[0],p[1],p[2],p[3]],[p[4],p[5],p[6],p[7]],[p[0],p[1],p[5],p[4]],[p[2],p[3],p[7],p[6]],[p[1],p[2],p[6],p[5]],[p[0],p[3],p[7],p[4]]]


def cylinder_faces(cx, cy, z0, radius, height, segments=72):
    bottom, top = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        bottom.append((cx + radius*math.cos(a), cy + radius*math.sin(a), z0))
        top.append((cx + radius*math.cos(a), cy + radius*math.sin(a), z0 + height))
    faces = [bottom, top]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append([bottom[i], bottom[j], top[j], top[i]])
    return faces


def add_poly(ax, faces, color=(0.72,0.72,0.72,1), edge=(0.08,0.08,0.08,1), lw=0.5):
    ax.add_collection3d(Poly3DCollection(faces, facecolor=color, edgecolor=edge, linewidths=lw))


def add_render_model(ax):
    add_poly(ax, cylinder_faces(0,0,0,28,6))
    add_poly(ax, cylinder_faces(0,0,6.2,5,0.2), color=(0.02,0.02,0.02,1))
    for angle in [0,90,180,270]:
        x = 18 * math.cos(math.radians(angle)); y = 18 * math.sin(math.radians(angle))
        add_poly(ax, cylinder_faces(x,y,6.3,2.2,0.2,36), color=(0.02,0.02,0.02,1))
    add_poly(ax, cuboid_faces((-12,-7,6),(24,14,28)), color=(0.68,0.68,0.68,1))
    add_poly(ax, cylinder_faces(0,0,34,8,10), color=(0.62,0.62,0.62,1))
    add_poly(ax, cylinder_faces(0,0,44.3,2.2,0.2,36), color=(0.02,0.02,0.02,1))
    add_poly(ax, cuboid_faces((-18,-10,6),(6,20,22)), color=(0.66,0.66,0.66,1))
    add_poly(ax, cuboid_faces((12,-10,6),(6,20,22)), color=(0.66,0.66,0.66,1))


def render_view(out_path, elev, azim):
    fig = plt.figure(figsize=(5.12,5.12), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    add_render_model(ax)
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlim(-38,38); ax.set_ylim(-38,38); ax.set_zlim(0,55)
    ax.set_box_aspect((1,1,0.9))
    ax.axis("off")
    fig.patch.set_facecolor("white")
    plt.tight_layout(pad=0)
    plt.savefig(out_path, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    outdir = Path("./examples/part_003")
    view_dir = outdir / "views"
    view_dir.mkdir(parents=True, exist_ok=True)
    result = create_cadquery_model()
    cq.exporters.export(result, str(outdir / "part_003_gt.step"))
    cq.exporters.export(result, str(outdir / "part_003_gt.stl"))
    views = [(20,0),(20,180),(20,90),(20,-90),(90,0),(-60,0),(30,45),(30,135)]
    for i, (elev, azim) in enumerate(views):
        p = view_dir / f"view_{i}.png"
        render_view(p, elev, azim)
        print("saved", p)


if __name__ == "__main__":
    main()
