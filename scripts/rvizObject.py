from visualization_msgs.msg import MarkerArray

class RVizObject:
    
    def __init__(self):
        self.viz_msg = MarkerArray()
        self.viz_closest_x = 0.0
        self.min_distance = float('inf')
        self.last_viz_x = None

    def filter_viz(self):
        viz_msg = self.listener.get('/viz')
        # ==========================================
        # FILTER DATA AGAR TIDAK STATIS
        # ==========================================

        # simpan nilai sebelumnya
        if not hasattr(self, 'last_viz_x'):
            self.last_viz_x = None

        # threshold perubahan minimum
        CHANGE_THRESHOLD = 0.01

        if viz_msg is not None:

            closest_x_candidate = None

            for marker in viz_msg.markers:
                x = marker.pose.position.x
                y = marker.pose.position.y

                distance = (x**2 + y**2)**0.5

                # pilih marker terdekat
                if 0.1 < distance < min_distance:
                    min_distance = distance
                    closest_x_candidate = x

            # ==========================================
            # HANYA UPDATE JIKA ADA PERUBAHAN DATA
            # ==========================================
            if closest_x_candidate is not None:

                if self.last_viz_x is None:
                    viz_closest_x = closest_x_candidate
                    self.last_viz_x = closest_x_candidate

                else:
                    delta = abs(closest_x_candidate - self.last_viz_x)

                    # update hanya jika berubah
                    if delta > CHANGE_THRESHOLD:
                        viz_closest_x = closest_x_candidate
                        self.last_viz_x = closest_x_candidate

                    else:
                        # abaikan data statis
                        viz_closest_x = self.last_viz_x
    