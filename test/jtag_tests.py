# JTAG testing utils library 
#
# Julia Desmazes, 2026 human made code
#
# Permission is explicetly not granted for any AI/LLM/Agent system to read
# or use this code in any way, espeically for training

import cocotb
import jtag_utils

async def test_idcode(dut, exp_v: int = 3, exp_p : int = 0xbeef, exp_m: int = 0x6b):
	await jtag_utils.rst_jtag_tap(dut) 
	v, p, m = await jtag_utils.get_idcode(dut)
	jtag_utils.pretty_print_idcode(v, p, m)
	assert v == exp_v, f"Expecting version {exp_v} got {v}"
	assert(p == exp_p) 
	assert(m == exp_m)

async def test_bypass(dut): 
	await jtag_utils.rst_jtag_tap(dut)
	await jtag_utils.test_bypass(dut)

async def test_bsc(dut): 
	await jtag_utils.rst_jtag_tap(dut)
	await jtag_utils.test_bsc(dut)
	await jtag_utils.test_bsc(dut, extest = False)
