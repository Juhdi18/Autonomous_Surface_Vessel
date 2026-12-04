import time
import subprocess
import signal
import os
from datetime import datetime
import rospy
import shutil
import pandas as pd

class RobotLogger:
    def __init__(self):
        self.base_path = "/home/juhdi/Skripsi_ws/src/skripsi/output"
        os.makedirs(self.base_path, exist_ok=True)
        self.bag_process = None
        self.bag_file = os.path.join(self.base_path, f"log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.bag")

    def start_recording(self, filename=None):
        if filename is not None:
            if not filename.endswith(".bag"):
                filename += ".bag"
            self.bag_file = os.path.join(self.base_path, filename)
        else:
            self.bag_file = os.path.join(self.base_path, f"log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.bag")

        if self.bag_process is None:
            # Perekaman rosbag dijalankan di background
            self.bag_process = subprocess.Popen(
                ["rosbag", "record", "-O", self.bag_file, "/yolo_object_stats", "/camera_angle"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            rospy.loginfo(f"Recording started → {self.bag_file}")

    def stop_recording(self):
        if self.bag_process is not None:
            # Mengirim SIGINT (Ctrl+C) agar rosbag menutup file .bag dengan benar (tidak corrupt)
            self.bag_process.send_signal(signal.SIGINT)
            self.bag_process.wait()
            time.sleep(1)
            self.bag_process = None
            rospy.loginfo("Recording stopped")
        
    def reset_recording(self):
        self.stop_recording()
        if os.path.exists(self.bag_file):
            os.remove(self.bag_file)

        folder_name = self.bag_file.replace(".bag", "")
        if os.path.exists(folder_name):
            shutil.rmtree(folder_name)
        
        self.bag_file = os.path.join(
            self.base_path,
            f"log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.bag"
        )
        rospy.loginfo("Recording reset")

    def convert_to_csv(self):
        self.stop_recording()
        topics = ["/yolo_object_stats", "/camera_angle"]

        if not os.path.exists(self.bag_file):
            rospy.logerr("Bag file not found!")
            return

        try:
            folder_name = self.bag_file.replace(".bag", "")
            if os.path.exists(folder_name):
                shutil.rmtree(folder_name)
            os.makedirs(folder_name)

            for topic in topics:
                topic_name = topic.strip("/").replace("/", "_")
                output_file = os.path.join(folder_name, f"{topic_name}.csv")

                # Ekstrak data topik dari bagfile menggunakan rostopic echo plot format (-p)
                with open(output_file, "w") as f:
                    result = subprocess.run(
                        ["rostopic", "echo", "-b", self.bag_file, "-p", topic],
                        stdout=f,
                        stderr=subprocess.DEVNULL
                    )

                if result.returncode != 0:
                    rospy.logwarn(f"Failed export: {topic}")
                else:
                    try:
                        # Baca file CSV hasil eksport
                        df = pd.read_csv(output_file)
                        
                        # Bersihkan spasi kosong yang sering muncul pada nama kolom bawaan ROS
                        df.columns = df.columns.str.strip()

                        # Deteksi kolom waktu secara dinamis (mengantisipasi '%time' atau 'time')
                        time_col = [col for col in df.columns if 'time' in col]

                        if time_col and len(df) > 0:
                            actual_time_col = time_col[0]
                            t0 = df[actual_time_col].iloc[0]

                            # Normalisasi epoch timestamp (nanoseconds) ke detik relatif (0, 1, 2...)
                            df["time_sec"] = (df[actual_time_col] - t0) / 1e9
                            
                            # Pindahkan kolom 'time_sec' ke posisi paling kiri agar rapi saat dibaca
                            cols = ['time_sec'] + [c for c in df.columns if c != 'time_sec']
                            df = df[cols]

                            # Simpan kembali perubahan ke file CSV
                            df.to_csv(output_file, index=False)
                            rospy.loginfo(f"Saved & Normalized → {output_file}")
                        else:
                            rospy.logwarn(f"No time column found or empty data in {topic_name}")

                    except Exception as e:
                        rospy.logwarn(f"Failed to process CSV for {topic_name}: {e}")

            rospy.loginfo(f"📁 Processing complete for → {self.bag_file}")

        except Exception as e:
            rospy.logerr(f"CSV export error: {e}")