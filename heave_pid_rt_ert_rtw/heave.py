import serial
import time
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
from heave_pid_rt_py import HeavePID

PORT = "/dev/ttyS4"
BAUD = 115200

HEAVE_GOAL = 0.0
CONTROL_PERIOD = 0.2
OFFSET_PRESSURE = 0.0
OFFSET_TEMPERATURE = 0.0
OFFSET_DEPTH = 0.0
OFFSET_ALTITUDE = 0.0
offset_set=False

PWM_NEUTRAL = 1500
PWM_MIN=1100
PWM_MAX=1900

LOG_FILE = "heave_pid_log.txt"
EXCEL_FILE = "T200.xlsx"

df = pd.read_excel(EXCEL_FILE)

PWM = df["PWM"].to_numpy()

thrust_data = {}
voltages = []

for col in df.columns:
    if col.startswith("Thrust_"):
        voltage = float(col.replace("Thrust_", "").replace("V", ""))
        thrust_data[voltage] = df[col].to_numpy()
        voltages.append(voltage)

voltages = np.array(sorted(voltages))


def thrust_at_voltage(voltage):
    thrust_matrix = np.array([thrust_data[v] for v in voltages])

    thrust_interp = [
        interp1d(
            voltages,
            thrust_matrix[:, i],
            kind="linear",
            fill_value="extrapolate"
        )
        for i in range(len(PWM))
    ]

    return np.array([f(voltage) for f in thrust_interp])


def thrust_to_pwm(desired_thrust, voltage):
    thrust_curve = thrust_at_voltage(voltage)

    pwm_interp = interp1d(
        thrust_curve,
        PWM,
        kind="linear",
        bounds_error=False,
        fill_value=(PWM[0], PWM[-1])
    )

    return float(pwm_interp(desired_thrust))


# ---------------- SERIAL PARSER ----------------
def parse_ptda(line):
    """
    Expected format:
    pressure/temperature/depth/altitude
    """
    try:
        p, t, d, a = map(float, line.split("/"))
        return p, t, d, a
    except Exception:
        return None


# ---------------- MAIN LOOP ----------------
def main():
    global offset_set, OFFSET_PRESSURE, OFFSET_TEMPERATURE, OFFSET_DEPTH. OFFSET_ALTITUDE
    ser = serial.Serial(PORT, BAUD, timeout=1)
    pid = HeavePID()

    print("\nLive Heave PID Control Running... (CTRL+C to stop)\n")

    with open(LOG_FILE, "w") as log:
        log.write("Depth,Pressure,Temperature,FL,FR,BL,BR\n")

        last_time = time.time()

        pwm={'FL':1500, 'FR':1500, 'BL':1500, 'BR':1500}
        
        while True:
            line = ser.readline().decode("ascii", errors="ignore").strip()
            if not line:
                continue

            data = parse_ptda(line)
            if data is None:
                continue

            if not offset_set:
                OFFSET_PRESSURE, OFFSET_TEMPERATURE, OFFSET_DEPTH, OFFSET_ALTITUDE = data
                offset_set = True
                print(f"Offset locked at depth={OFFSET_DEPTH}")
                continue


            pressure, temperature, depth, altitude = data

            # ---- PID STEP (rate-controlled) ----
            now = time.time()
            if now - last_time >= CONTROL_PERIOD:
                last_time = now

                depth_rel = depth-OFFSET_DEPTH
                if abs(depth_rel-HEAVE_GOAL) > 0.1:
                    pid.set_inputs(depth_measured=depth_rel,
                                   depth_goal=HEAVE_GOAL)

                    pid.step()
                    out = pid.get_outputs()

                    pwm["FL"] = round(thrust_to_pwm(out["FL"], 14.0))
                    pwm["FR"] = round(thrust_to_pwm(out["FR"], 14.0))
                    pwm["BL"] = round(thrust_to_pwm(out["RL"], 14.0))
                    pwm["BR"] = round(thrust_to_pwm(out["RR"], 14.0))

                log.write(
                    f"{depth},{pressure},{temperature},"
                    f"{pwm['FL']},{pwm['FR']},{pwm['BL']},{pwm['BR']}\n"
                )
                log.flush()

                print(
                    f"Depth={depth:.2f} m | "
                    f"P={pressure:.1f} Pa | "
                    f"T={temperature:.2f} C | "
                    f"PWM: {pwm['FL']} {pwm['FR']} {pwm['BL']} {pwm['BR']}"
                )

                out_str=(f"{pwm['BL']}/{pwm['FR']}/1530/1500/{pwm['BR']}/{pwm['FL']}/1500/1500/\n")
                ser.write(out_str.encode("ascii"))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
