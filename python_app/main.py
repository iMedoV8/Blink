"""Blink Live. Run from the project folder: python -m python_app.main"""

import argparse
import sys
from datetime import UTC, datetime

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QApplication, QMessageBox

from python_app.camera import FpsCounter
from python_app.detector import Pipeline, load_params
from python_app.storage.db import (
    DEFAULT_DB,
    add_participant,
    connect,
    end_session,
    init_db,
    start_session,
)
from python_app.window import DISCLAIMER, BlinkWindow

PARAMS_FILE = "models/params_v0.json"  # change to the newest version when it exists


class Worker(QThread):
    """The second line of work: camera -> measurements -> model -> rows. Never touches widgets."""

    result = Signal(object)  # a StepResult, or None when the camera is lost

    def __init__(self, make_camera, make_vision, pipeline, db_path, session):
        super().__init__()
        self.make_camera = make_camera
        self.make_vision = make_vision
        self.pipeline = pipeline
        self.db_path = db_path
        self.session = session

    def run(self):  # this method runs on the worker thread
        init_db(self.db_path)
        conn = connect(self.db_path)  # opened here: a connection belongs to one thread
        camera = None
        try:
            participant = self.session["participant"]
            if participant:
                add_participant(conn, participant)  # the session must name a saved code
            start_session(
                conn,
                self.pipeline.session_id,
                self.session["session_type"],
                participant,
                self.session["lighting"],
                self.session["camera_angle"],
                self.session["params_version"],
            )
            fps, last_flush, t_ms = FpsCounter(), 0, 0
            try:
                try:
                    vision = self.make_vision()
                    camera = self.make_camera()
                except Exception:
                    self.result.emit(None)
                    return
                while not self.isInterruptionRequested():
                    frame = camera.read()
                    if frame is None:
                        self.result.emit(None)  # the window shows "Camera lost"
                        self.msleep(100)
                        continue
                    t_ms = frame.t_ms
                    out = self.pipeline.step(vision.process(frame))
                    out.image, out.fps = frame.image, fps.tick(t_ms)
                    self.result.emit(out)
                    if t_ms - last_flush >= 1000:  # write a batch once a second
                        self.pipeline.flush(conn)
                        last_flush = t_ms
            finally:
                self.pipeline.stop(t_ms)
                self.pipeline.flush(conn)
                end_session(conn, self.pipeline.session_id, self.pipeline.valid_ms / 1000)
        finally:
            conn.close()
            if camera is not None:
                camera.close()


def on_action(name: str, pipeline: Pipeline) -> None:
    """Keys and buttons from the window. The study screens add set-up, trials and ratings."""
    if name == "acknowledge":
        pipeline.acknowledge()
    elif name == "mute":
        pipeline.sound_on = not pipeline.sound_on


def main() -> int:
    parser = argparse.ArgumentParser(description="Blink Live")
    parser.add_argument(
        "--session-type", default="demo", choices=["setup", "study", "challenge", "demo"]
    )
    parser.add_argument("--participant")  # P01, P02, ... never a name
    parser.add_argument("--lighting")  # bright / dim
    parser.add_argument("--camera", dest="camera_angle")  # center / side
    args = parser.parse_args()

    app = QApplication(sys.argv)
    params, status = load_params(PARAMS_FILE)
    window = BlinkWindow(params["states"] if params else [], status)
    window.show()
    QMessageBox.information(window, "Blink", DISCLAIMER)  # the start-up disclaimer (SAFETY)
    if params is None:
        return app.exec()  # UNCALIBRATED: show why, detect nothing

    import cv2

    from python_app.camera import Camera
    from python_app.vision import Vision

    started = datetime.now(UTC)
    session_id = f"S{started:%Y%m%d%H%M%S}"
    pipeline = Pipeline(params, session_id, started)
    worker = Worker(
        make_camera=lambda: Camera(cv2.VideoCapture(0)),
        make_vision=lambda: Vision.create(yolo_every_n=params["timing"]["yolo_every_n_frames"]),
        pipeline=pipeline,
        db_path=DEFAULT_DB,
        session={
            "session_type": args.session_type,
            "participant": args.participant,
            "lighting": args.lighting,
            "camera_angle": args.camera_angle,
            "params_version": params["params_version"],
        },
    )
    worker.result.connect(window.show_result)  # signal -> slot, delivered on the window's thread
    window.action.connect(lambda name: on_action(name, pipeline))
    app.aboutToQuit.connect(worker.requestInterruption)
    app.aboutToQuit.connect(worker.wait)  # let the worker save its last rows
    worker.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
