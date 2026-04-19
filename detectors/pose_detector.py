from ultralytics import YOLO
import numpy as np
import config
from utils.cli import print_info

class PoseDetector:
    def __init__(self):
        print_info(f"Loading YOLO model: {config.YOLO_MODEL_NAME} on {config.DEVICE}...")
        self.model = YOLO(config.YOLO_MODEL_NAME)
        # Force device if possible (Ultralytics handles this internally usually, but good to be explicit if passed)
        # self.model.to(config.DEVICE) 

    def detect(self, frame):
        """
        Runs tracking on the frame.
        Returns:
            dict: { person_id: { 'bbox': [x1,y1,x2,y2], 'keypoints': [[x,y,conf], ...], 'conf': float } }
        """
        results = self.model.track(frame, persist=True, verbose=False, device=config.DEVICE)
        
        persons = {}
        if results[0].boxes is None or results[0].boxes.id is None:
            return persons

        ids = results[0].boxes.id.cpu().numpy().astype(int)
        bboxes = results[0].boxes.xyxy.cpu().numpy()
        
        # Keypoints: result is (N, 17, 2) usually xy, or (N, 17, 3) if conf included?
        # Ultralytics .keypoints.data is (N, 17, 3) [x, y, conf]
        # .keypoints.xy is (N, 17, 2)
        # .keypoints.conf is (N, 17)
        keypoints_xy = results[0].keypoints.xy.cpu().numpy()
        keypoints_conf = results[0].keypoints.conf.cpu().numpy()

        # Vectorized combination of xy and confidence
        if keypoints_conf is not None:
            # keypoints_conf is (N, 17), we need (N, 17, 1) to concatenate with (N, 17, 2)
            all_kps = np.concatenate([keypoints_xy, keypoints_conf[..., np.newaxis]], axis=-1)
        else:
            all_kps = np.concatenate([keypoints_xy, np.zeros((*keypoints_xy.shape[:2], 1))], axis=-1)

        # Vectorized average keypoint confidence calculation
        # all_kps is (N, 17, 3), axis 1 is keypoints, axis 2 is [x, y, conf]
        mean_confs = all_kps[:, :, 2].mean(axis=1)

        for i, person_id in enumerate(ids):
            persons[person_id] = {
                'bbox': bboxes[i],
                'keypoints': all_kps[i],
                'conf': mean_confs[i]
            }
        
        return persons
