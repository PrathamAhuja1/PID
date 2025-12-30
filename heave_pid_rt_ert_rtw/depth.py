import serial
import time
import re

PORT = "COM10"
BAUD = 115200
TIMEOUT = 1.0

ser=serial.Serial(PORT, BAUD, timeout=TIMEOUT)
line=ser.readline()
print(line)
#     """
#     Parses pressure, temperature, depth, altitude from a serial line.
#     Returns dict or None if parsing fails.
#     """

#     # Remove whitespace
#     line = line.strip()

#     # ---------- FORMAT 1: CSV ----------
#     if "," in line:
#         parts = line.split(",")
#         if len(parts) == 4:
#             try:
#                 return {
#                     "pressure": float(parts[0]),
#                     "temperature": float(parts[1]),
#                     "depth": float(parts[2]),
#                     "altitude": float(parts[3]),
#                 }
#             except ValueError:
#                 pass

#     # ---------- FORMAT 2 & 3: Key-Value ----------
#     matches = re.findall(r'([PTDA])\s*[:=]\s*([-+]?\d*\.?\d+)', line)
#     if matches:
#         data = {}
#         for key, value in matches:
#             value = float(value)
#             if key == 'P':
#                 data["pressure"] = value
#             elif key == 'T':
#                 data["temperature"] = value
#             elif key == 'D':
#                 data["depth"] = value
#             elif key == 'A':
#                 data["altitude"] = value

#         if len(data) == 4:
#             return data

#     return None


# def main():
#     ser = serial.Serial(PORT, BAUD, timeout=TIMEOUT)
#     time.sleep(2)  # allow device reset

#     print("Reading environmental data from", PORT)
#     print("Press CTRL+C to stop\n")

#     try:
#         while True:
#             line = ser.readline().decode("ascii", errors="ignore")
#             if not line:
#                 continue

#             data = parse_line(line)
#             if data:
#                 print(
#                     f"P={data['pressure']:8.2f}/"
#                     f"T={data['temperature']:6.2f}/"
#                     f"D={data['depth']:6.2f}/"
#                     f"A={data['altitude']:6.2f}"
#                 )

#     except KeyboardInterrupt:
#         print("\nStopped by user")

#     finally:
#         ser.close()


# if __name__ == "__main__":
#     main()
