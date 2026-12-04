#!/usr/bin/env python3
"""
Buoyancy node realistis untuk surface vehicle (ASV/USV katamaran).

Prinsip:
  - Gaya apung HANYA aktif saat robot terendam (z < hull_z/2)
  - Gaya proporsional terhadap volume yang terendam (bukan konstan)
  - Ada damping hidrodinamik vertikal untuk cegah osilasi
  - Ada water surface force: gaya permukaan air menahan robot agar tidak terbang
"""

import rospy
from geometry_msgs.msg import Wrench, Point
from gazebo_msgs.srv import ApplyBodyWrench, GetLinkState

# ─────────────────────────────────────────
# PARAMETER FISIK — sesuaikan dengan URDF
# ─────────────────────────────────────────
FLUID_DENSITY   = 1028.0   # kg/m³ (air laut)
GRAVITY         = 9.81     # m/s²

# Dimensi hull (dari catamaran.urdf.xacro)
HULL_HEIGHT     = 0.28     # m  (hull_z)
HULL_VOLUME     = 0.09    # m³ total kedua hull

# Massa total robot (dari URDF: hull×2 + bar×2 + payload + thruster×4 + base)
ROBOT_MASS      = 22.6     # kg

# Koefisien damping — naikkan jika masih osilasi
DAMPING_Z       = 1200.0   # N·s/m  (damping vertikal)
DAMPING_Z_AIR   = 50.0     # N·s/m  (damping kecil saat di udara, cegah jitter)

# Water surface stiffness — gaya "pegas" permukaan air
# Mencegah robot melambung ke atas permukaan
SURFACE_STIFF   = 3000.0   # N/m  (naikkan jika masih terbang)
SURFACE_ZONE    = 0.05     # m    (zona aktif di atas permukaan air)

# Frekuensi update
RATE_HZ         = 100      # Hz

# ─────────────────────────────────────────
# SETUP ROS
# ─────────────────────────────────────────
rospy.init_node('catamaran_buoyancy')

apply_wrench = rospy.ServiceProxy('/gazebo/apply_body_wrench', ApplyBodyWrench)
get_state    = rospy.ServiceProxy('/gazebo/get_link_state',    GetLinkState)

rospy.wait_for_service('/gazebo/apply_body_wrench')
rospy.wait_for_service('/gazebo/get_link_state')
rospy.loginfo("Buoyancy node ready")

rate     = rospy.Rate(RATE_HZ)
prev_z   = None
prev_t   = None

# z equilibrium: setengah hull terendam
Z_EQ = 0.0   # permukaan air di z=0

while not rospy.is_shutdown():
    try:
        # ── Ambil posisi robot ──
        resp  = get_state('catamaran::base_link', 'world')
        z     = resp.link_state.pose.position.z
        now   = rospy.Time.now().to_sec()

        # ── Hitung kecepatan vertikal ──
        vz = 0.0
        if prev_z is not None and prev_t is not None:
            dt = now - prev_t
            if dt > 1e-6:
                vz = (z - prev_z) / dt
        prev_z = z
        prev_t = now

        # ─────────────────────────────────────────
        # GAYA 1: Buoyancy (hanya saat terendam)
        # draft = seberapa dalam robot di bawah permukaan
        # ─────────────────────────────────────────
        draft = (HULL_HEIGHT / 2.0) - z          # positif = terendam
        draft = max(0.0, min(draft, HULL_HEIGHT)) # clamp: tidak bisa > hull_height

        frac       = draft / HULL_HEIGHT           # 0.0 = kering, 1.0 = terendam penuh
        F_buoyancy = FLUID_DENSITY * HULL_VOLUME * frac * GRAVITY

        # ─────────────────────────────────────────
        # GAYA 2: Water surface spring
        # Saat robot mencoba naik di atas permukaan,
        # permukaan air "menahan" seperti pegas
        # ─────────────────────────────────────────
        F_surface = 0.0
        if z > Z_EQ and z < (Z_EQ + SURFACE_ZONE):
            # Robot sedikit di atas equilibrium → tarik ke bawah
            penetration = z - Z_EQ
            F_surface   = -SURFACE_STIFF * penetration
        elif z >= (Z_EQ + SURFACE_ZONE):
            # Robot jauh di atas air → tidak ada gaya apung sama sekali
            F_buoyancy = 0.0
            F_surface  = 0.0

        # ─────────────────────────────────────────
        # GAYA 3: Damping hidrodinamik
        # Lebih besar saat terendam, kecil saat di udara
        # ─────────────────────────────────────────
        if frac > 0.01:
            # Terendam: damping penuh proporsional fraksi terendam
            F_damping = -(DAMPING_Z * frac) * vz
        else:
            # Di udara: damping kecil saja (tidak ada air)
            F_damping = -DAMPING_Z_AIR * vz

        # ── Total gaya vertikal ──
        F_total = F_buoyancy + F_surface + F_damping

        # ── Debug setiap 2 detik ──
        rospy.loginfo_throttle(2.0,
            f"z={z:.3f}m | draft={draft:.3f}m | frac={frac:.2f} | "
            f"F_buoy={F_buoyancy:.1f}N | F_surf={F_surface:.1f}N | "
            f"F_damp={F_damping:.1f}N | F_total={F_total:.1f}N | vz={vz:.3f}m/s"
        )

        # ── Terapkan ke Gazebo ──
        w = Wrench()
        w.force.z = F_total

        apply_wrench(
            body_name        = 'catamaran::base_footprint',
            reference_frame  = 'world',
            reference_point  = Point(0, 0, 0),
            wrench           = w,
            start_time       = rospy.Time(0),
            duration         = rospy.Duration(1.0 / RATE_HZ)
        )

    except Exception as e:
        rospy.logwarn_throttle(5.0, f'Buoyancy error: {e}')

    rate.sleep()