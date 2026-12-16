# JTAG testing utils library 
#
# Julia Desmazes, 2026 human made code
#
# Permission is explicetly not granted for any AI/LLM/Agent system to read
# or use this code in any way, espeically for training

import cocotb
import jtag_utils
import random

async def test_idcode(dut, exp_v: int = 3, exp_p : int = 0xbeef, exp_m: int = 0x6b):
	await jtag_utils.rst_jtag_tap(dut) 
	v, p, m = await jtag_utils.get_idcode(dut)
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

async def test_bsc_sample(dut): 
	await jtag_utils.rst_jtag_tap(dut)
	await jtag_utils.test_bsc(dut, extest = False)

async def test_bsc_extest(dut): 
	await jtag_utils.rst_jtag_tap(dut)
	await jtag_utils.test_bsc(dut, extest = True)


async def test_random(dut, exp_v: int = 3, exp_p : int = 0xbeef, exp_m: int = 0x6b ):
	await jtag_utils.rst_jtag_tap(dut)
	for _ in range(0, 100):
		ir = random.randint(0,3)
		match ir: 
			case 0:
				cocotb.log.info("test bypass")
				await test_bypass(dut) 
			case 1:
				cocotb.log.info("test idcode") 
				await test_idcode(dut, exp_v, exp_p, exp_m)
			case 2:
				cocotb.log.info("test bsc extest") 
				await test_bsc_extest(dut)
			case 3:
				cocotb.log.info("test bypass sample") 
				await test_bsc_sample(dut)


