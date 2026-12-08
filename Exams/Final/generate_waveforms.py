#!/usr/bin/env python3
"""
Generate the UART, I2C, USB, and CAN waveform PNGs used by the Final Exam (versions A and B), and
print the decoded answer-key data used by the solutions guide.

Reuses the frame builders from the USB/CAN quiz generator
(../../Quizzes/USB_CAN_Bus/generate_waveforms.py), which in turn reuses the
bit-level generators in ../../Serial_Waveform_Generation. The images are saved
into images/ for shared questions and into versionA/ and versionB/ for
version-specific questions.

Usage:
    python generate_waveforms.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "Quizzes" / "USB_CAN_Bus"))
sys.path.insert(0, str(ROOT / "Serial_Waveform_Generation"))
import generate_waveforms as quiz       # noqa: E402
import USB_Frame_Generator as usb       # noqa: E402
import CAN_Bus_Frame_Generator as can   # noqa: E402

import UART_Frame_Generator as uart      # noqa: E402
import I2C_Frame_Generator as i2c        # noqa: E402

# ================== Frame parameters for each exam version =================
VERSION_A = {
    "usb": {"speed": "low", "pid": "DATA0", "data": [0xF7]},
    "can": {"can_id": 0x31D, "data": [0xD2, 0x07], "rtr": 0, "ide": 0, "r0": 0},
    # Three nodes start transmitting at the same time (arbitration question).
    "arbitration": [0x3A6, 0x3A2, 0x3B1],
}
VERSION_B = {
    "usb": {"speed": "full", "pid": "DATA1", "data": [0xBF]},
    "can": {"can_id": 0x507, "data": [0xA3, 0xF8], "rtr": 0, "ide": 0, "r0": 0},
    "arbitration": [0x5D0, 0x5C4, 0x5CC],
}
# ============================================================================


def arbitration_result(ids):
    """Return (winner index, {loser index: 1-based ID bit where it loses})."""
    bits = [format(i, "011b") for i in ids]
    alive = set(range(len(ids)))
    lost = {}
    for pos in range(11):
        level = min(int(bits[n][pos]) for n in alive)
        for n in sorted(alive):
            if int(bits[n][pos]) != level:
                lost[n] = pos + 1
                alive.discard(n)
    (winner,) = alive
    return winner, lost


def main() -> int:
    uart_data = [0x96, 0xD3]
    uart_frame = uart.build_uart_frames(uart_data, data_bits=8, parity="even",
                                       stop_bits=2, idle_bits=4, inter_frame_bits=0)
    uart.plot_uart_waveform(uart_frame, uart_data, data_bits=8, parity="even", stop_bits=2,
                            filename=str(HERE / "images" / "uart.png"), show_bit_labels=False)
    uart.describe_frames(uart_data, data_bits=8, parity="even", stop_bits=2)

    i2c_addr, i2c_register, i2c_data = 0x53, 0x19, [0xA6]
    i2c_frame = i2c.build_i2c_write(i2c_addr, i2c_register, i2c_data)
    i2c.plot_i2c_waveform(i2c_frame, filename=str(HERE / "images" / "i2c.png"))
    i2c.describe_transaction(i2c_addr, "write", i2c_register, i2c_data, read_len=0)

    for label, version in (("A", VERSION_A), ("B", VERSION_B)):
        out_dir = HERE / f"version{label}"
        out_dir.mkdir(exist_ok=True)

        usb_case = quiz.build_usb_case(version["usb"])
        can_case = quiz.build_can_case(version["can"])

        usb_path = out_dir / "usb_waveform.png"
        can_path = out_dir / "can_waveform.png"
        usb.plot_usb_waveform(usb_case["states"], usb_case["speed"],
                              filename=str(usb_path), number_bits=True)
        can.plot_can_waveform(can_case["frame_text"], bit_time=can.BIT_TIME,
                              filename=str(can_path), number_bits=True)

        pid_bits = quiz.pid_bus_bits(usb.PIDS[usb_case["pid_name"]])
        data_bits = "".join(usb.int_to_bits_lsb_first(b, 8)
                            for b in usb_case["data_bytes"])
        can_id_bits = format(can_case["can_id"], "011b")
        winner, lost = arbitration_result(version["arbitration"])

        print(f"=== Version {label} ===")
        print(f"USB: {usb_case['speed']}-speed, PID={usb_case['pid_name']} "
              f"(bus bits {pid_bits}), data={quiz.tex_hex(usb_case['data_bytes'])} "
              f"(bus bits {data_bits}), bits 1..{usb_case['num_bits']}, "
              f"stuff bit(s) at {usb_case['stuff_cells'] or 'none'}")
        print("  fields:", ", ".join(f"{k} {v[0]}-{v[1]}"
                                     for k, v in usb_case["ranges"].items()))
        print(f"CAN: ID=0x{can_case['can_id']:03X} ({can_id_bits}), "
              f"data={quiz.tex_hex(can_case['data_bytes'])}, "
              f"bits 1..{can_case['num_bits']}, "
              f"stuff bit(s) at {can_case['stuff_cells']}")
        print("  fields:", ", ".join(f"{k} {v[0]}-{v[1]}"
                                     for k, v in can_case["ranges"].items()))
        print("Arbitration:")
        for n, i in enumerate(version["arbitration"], start=1):
            note = ("wins" if n - 1 == winner
                    else f"loses at ID bit {lost[n - 1]}")
            print(f"  Node {n}: 0x{i:03X} = {i:011b} -> {note}")
        print(f"Wrote {usb_path.name} and {can_path.name} to {out_dir}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
