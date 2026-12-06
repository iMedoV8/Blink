# python_app/tests/test_bench.py
import numpy as np
from pytest import approx, mark

from python_app.bench import alert_bound_ms, run, summarise
from python_app.camera import Frame


def test_speed_summary_of_known_frame_times():
    s = summarise([float(t) for t in range(1, 101)], seconds=10)  # 100 frames in 10 s
    assert s["fps"] == 10
    assert s["p50_ms"] == approx(50.5)
    assert s["p95_ms"] == approx(95.05)


@mark.parametrize("miss_first_frame", [False, True])
def test_speed_loop_on_a_fake_camera_and_clock_gives_known_numbers(miss_first_frame):
    frame = Frame(image=np.zeros((1, 1, 3), dtype=np.uint8), t_ms=0)

    class FakeCamera:
        def __init__(self):
            self.miss_next_frame = miss_first_frame

        def read(self):
            if self.miss_next_frame:
                self.miss_next_frame = False
                return None
            return frame

    class FakeClock:
        def __init__(self):
            self.now_ms = 0

        def __call__(self):
            now = self.now_ms
            self.now_ms += 1
            return now / 1000

    clock = FakeClock()
    delays_ms = iter([5, 10, 15])

    def step(read_frame):
        assert read_frame is frame
        clock.now_ms += next(delays_ms)

    times = run(FakeCamera(), step, seconds=0.04, clock=clock)

    assert times == approx([6, 11, 16])  # Includes the clock's 1 ms increment.
    summary = summarise(times, seconds=0.04)
    assert summary["fps"] == 75
    assert summary["p50_ms"] == approx(11)
    assert summary["p95_ms"] == approx(15.5)


def test_speed_alert_bound_adds_step_frame_gap_p95_and_refresh():
    timing = {"step_ms": 500, "observation_hz": 10}
    bound = alert_bound_ms(timing, p95_ms=30, refresh_ms=1000 / 60)
    assert bound == approx(646.67, abs=0.01)
