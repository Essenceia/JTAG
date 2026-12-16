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

# assume eth is dissabled
async def test_metrics_simple(dut, eth_cnt: int = 5, eth_reg_cnt: int = 2): 
	await jtag_utils.rst_jtag_tap(dut)
	for addr in range(0, pow(2, eth_cnt)): 
		unit_addr = int(addr / eth_reg_cnt)
		reg_addr = addr % eth_reg_cnt
		# addr here is actually the next read's address since we are pre-loading the 
		# addr as we shift the tdi during shift dr read
		if addr <= eth_reg_cnt*eth_cnt: 
			exp_data = 0x0000
		else: 
			exp_data = 0xffff
		read_reg = await jtag_utils.scan_user_reg(dut, unit_addr, reg_addr, eth_cnt, reg_cnt = 2, 
			ureg_data_w = 16, validate_addr = False, first_user_reg_read = (addr == 0))
		if (addr != 0):
			assert read_reg == exp_data , f"Missmatch for addr {addr}:\ngot {read_reg}\nexp {exp_data}"
			
