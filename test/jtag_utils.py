# JTAG testing utils library 
#
# Julia Desmazes, 2025, human made code

import cocotb
from cocotb.triggers import ClockCycles
from cocotb.types import LogicArray
import random 

EXTEST = 0
IDCODE = 1
SAMPLE_PRELOAD = 2
USER_REG = 3
SCAN_CHAIN = 4
BYPASS = 7
IR_L = 3 

USER_REG_W = 8

RMII_IN_W = 4
BIDIR_W = 21

def set_cmd(dut,tms=False, tdi=False):
	if (tms):
	    dut.tms.value = 1
	else:
		dut.tms.value = 0
	if (tdi):
	    dut.tdi.value = 1
	else: 
		dut.tdi.value = 0

def bytearray_to_hex(a : bytearray)->int: 
	num = int("".join(str(b) for b in a), 2)
	return num

# jtag tap is placed in rst after at least 5 TMS transitions
# then transition the fsm to idle
async def rst_jtag_tap(dut):
	x = random.randint(5, 20)
	for _ in range(0,x):
	    set_cmd(dut,tms=True)
	    await ClockCycles(dut.tck, 1)
	
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
   
   
# assumes we are starting our command from the idle position
async def set_ir(dut, ir, irl=IR_L):
	# idle 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# dr select
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
 
	# ir select 
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
	
	# capture ir
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
   
	# shift ir
	for i in range(0, irl):
	    tdi = (ir >> i) & 0x1
	    set_cmd(dut,tms=(i == irl-1), tdi=(tdi == 1))
	    await ClockCycles(dut.tck, 1)
	
	# exit 1r
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
	
	# update ir
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

	# got back to idle
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

# starting from idle, read the data register of length drl
async def read_dr(dut, drl, tdi_buffer=bytearray(0), bypass_read=False):
	ret = 0
   
	if (len(tdi_buffer) == 0):
	    tdi_buffer = bytearray(drl)

	# idle 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# dr select
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
	 
	# capture dr
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
	
	# shift dr
	for i in range(0, drl):
		await cocotb.triggers.FallingEdge(dut.tck)
		tdo = dut.tdo.value
		if not(bypass_read):
			cocotb.log.debug(f"{i} read ret {hex(ret)} val of tdo {tdo}")
			ret |= int(tdo) << i
		set_cmd(dut,tms=(i == drl-1), tdi=(tdi_buffer[i] == 1))
		await ClockCycles(dut.tck, 1)
	
	# exit 1r
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
	
#	tdo = dut.tdo.value
#	if not(bypass_read):
#		ret |= int(tdo) << drl-1
	
	# update dr
	cocotb.log.info("Expecting to at update DR") 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)

	# got back to idle
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

	return ret

# decode and pretty print idcode format 
# { version 4b, part_num 16b, manifacturer_id 11b, 1'b1 }
#
def decode_idcode(idcode):
	assert(idcode & 0x1)
	idcode = idcode >> 1
	manif = idcode & 0x7ff
	idcode = idcode >> 11
	part = idcode & 0xffff
	idcode = idcode >> 16
	v = idcode & 0xf
	return v, part, manif

def pretty_print_idcode(v, part, manif):
	cocotb.log.info("idcode: { version %s, part num %s, manifacturer id %s}", hex(v), hex(part), hex(manif))

async def get_idcode(dut):
	await set_ir(dut, IDCODE, IR_L)
	cocotb.log.debug("start read dr")
	idcode = await read_dr(dut, 32)
	v, p, m = decode_idcode(idcode)
	pretty_print_idcode(v,p,m)
	return v,p, m

async def test_bypass(dut):
	await set_ir(dut, BYPASS)

	# go to shift dr mode
	
	# idle 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# dr select
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
 
	# capture dr
	set_cmd(dut,tms=False)
	cocotb.log.info("capture dr") 
	await ClockCycles(dut.tck, 1)
   
	# shift dr
	x = random.randint(2, 50)
	tdi_buffer = bytearray(0)
	tdo_buffer = bytearray(0)
	tdi_buffer.append(0) # 0 is addred during DR CAPTURE
	# write tdi in and tdo
	# data shifted in on the rising edge of tck is 
	# shifted out on the falling edge of tck
	for i in range(0, x):
		tdi = random.randint(0,1)
		set_cmd(dut,tms=(i == x-1), tdi=(tdi == 1))
		if i != x-1:
			tdi_buffer.append(tdi)
		await cocotb.triggers.FallingEdge(dut.tck) 
		
		tdo = dut.tdo.value
		tdo_buffer.append(tdo)
   
		await ClockCycles(dut.tck, 1)

	# exit 1r
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)

	# check bypass results, input should match output
	cocotb.log.debug("tdi %s", tdi_buffer)
	cocotb.log.debug("tdo %s", tdo_buffer)
	assert tdi_buffer == tdo_buffer, f"bypass missmatch\ntdi buffers {tdi_buffer}\ntdo buffers {tdo_buffer}"
	 
	# update dr
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

	# got back to idle
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)


def set_random_input_pin_data(dut, phy_cnt: int = 5):
	pin_i = bytearray(0)
	val = 0
	for i in range(0, phy_cnt * 4):
		if i == 0: 
			x = 1
		else: 
			x = 0 
		#x = random.randint(0,1)
		pin_i.append(x)
		val = val | ( x << i )
	dut.input_PAD.value = val

	pin_i.reverse()
	return pin_i 

def set_random_output_pin_data(bidir_w : int = BIDIR_W, phy_cnt : int = 5):
	pin_o = bytearray(0)
	bidir_out = 0
	for i in range(0, bidir_w):
		x = random.randint(0,1)
		pin_o.append(x)
		#bidir_out = bidir_out | (pin_o[i] << (bidir_w - i))
		bidir_out = bidir_out | (x << i)

	bsc_length = phy_cnt * (RMII_IN_W) + bidir_w + 1 
	pin_o = pin_o.ljust(bsc_length, b"\x00")
	return bidir_out, pin_o

async def test_bsc(dut, bidir_w: int = BIDIR_W, phy_cnt: int = 5, extest=True):
	# set ir
	if (extest):
		await set_ir(dut, EXTEST) 
	else:	
		await set_ir(dut, SAMPLE_PRELOAD) 

	 # idle 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# dr select
	set_cmd(dut,tms=False)

	# set data on the input pins to a known state
	expected_bsc_in = set_random_input_pin_data(dut)
	assert(len(expected_bsc_in) == phy_cnt * 4)
	cocotb.log.debug(f"expected_bsc_in {hex(bytearray_to_hex(expected_bsc_in))}")

	await ClockCycles(dut.tck, 1)
 
	# capture dr - sample data on the external pins
	bidir_out, tdi_buffer = set_random_output_pin_data()
	cocotb.log.info(f"tdi buffer {tdi_buffer} len({len(tdi_buffer)})")

	set_cmd(dut,tms=False, tdi = (tdi_buffer[0] == 1)) 
	await ClockCycles(dut.tck, 1)
   
	# shift dr, write expected output pin data over tdi
	# capture shifted out values writen over input pins over tdo
	tdo_buffer = bytearray(0)
	
	# write tdi in and tdo
	bsc_length = phy_cnt * RMII_IN_W + bidir_w
	for i in range(0, bsc_length):

		set_cmd(dut,tms=(i == bsc_length-1), tdi=(tdi_buffer[i+1] == 1))
		cocotb.log.debug(f"{i} tdi {tdi_buffer[i+1]}")

		await cocotb.triggers.FallingEdge(dut.tck) 
		tdo = dut.tdo.value
		# read captured input pin values captured during capture_dr
		if (i > bidir_w - 1):
			cocotb.log.debug(f"{i} tdo {tdo}")
			tdo_buffer.append(tdo)
		await ClockCycles(dut.tck, 1)
	
	# exit 1r
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# check captured bits values match inputs
	cocotb.log.debug(f"expected {expected_bsc_in} len({len(expected_bsc_in)})")
	cocotb.log.debug(f"got	   {tdo_buffer} len({len(tdo_buffer)})")
	assert expected_bsc_in == tdo_buffer, f"bsc missmatch\nexpected {expected_bsc_in.hex()}\ngot      {tdo_buffer.hex()}"
 
	# update dr
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

	# check output pin's are the same
	if extest:
		bidir_pad = dut.bidir_PAD.value
		bidir_pad_rev = LogicArray(reversed(bidir_pad), bidir_pad.range)
		assert bidir_out == bidir_pad_rev, f"Output driven pads missmatch\nexpected {hex(bidir_out)}\ngot {bidir_pad_rev}" 

	# got back to idle
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
	
async def scan_user_reg(dut, unit_addr, reg_addr, eth_cnt: int = 5, reg_cnt: int = 2, ureg_data_w: int = USER_REG_W,  validate_addr: bool = True, first_user_reg_read=False):
	if first_user_reg_read:
	    await set_ir(dut, USER_REG)

	if (validate_addr):	
		assert(unit_addr >= 0 and unit_addr <= eth_cnt)
		assert(reg_addr >= 0 and reg_addr <= reg_cnt)
	assert reg_cnt == 2, "update shift in code amount bellow"

	addr = unit_addr << 1 | reg_addr
	tdi_buffer = bytearray(ureg_data_w)
	for x in range(0, ureg_data_w):
	    tdi_buffer[x] |= addr >> x & 0x1
	assert(len(tdi_buffer) == ureg_data_w)

	cocotb.log.info(f"reading addr {addr} tdi {tdi_buffer}") 
	
	user_reg =  await read_dr(dut, ureg_data_w, tdi_buffer, first_user_reg_read)
	
	return user_reg
	
async def manual_scan_chain_clk_cycle(logic_clk, logic_clk_delay, logic_clk_unit):
	logic_clk.value = 0;
	await cocotb.triggers.Timer(logic_clk_delay/2, unit=logic_clk_unit)
	logic_clk.value = 1;
	await cocotb.triggers.Timer(logic_clk_delay/2, unit=logic_clk_unit)
	logic_clk.value = 0;
 
async def test_scan_chain(dut, sc_length, logic_clk, logic_clk_delay, logic_clk_unit):
	await set_ir(dut, SCAN_CHAIN)

	# go to shift dr mode
	
	# idle 
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
   
	# dr select
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
 
	# capture dr
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)
   
	# shift dr
	x = (sc_length * 2)+2
	tdi_buffer = LogicArray('Z'*x, x)
	tdo_buffer = LogicArray('Z'*x, x)
	# write tdi in and tdo
	for i in range(0, x):
		tdi = random.randint(0,1)
		if i != x-1:
			# droping last tdi, not part of capture
			tdi_buffer[i] = tdi
		set_cmd(dut,tms=(i == x-1), tdi=(tdi == 1))
		# let state propage though logic clk
		await manual_scan_chain_clk_cycle(logic_clk, logic_clk_delay, logic_clk_unit)
		await ClockCycles(dut.tck, 1)
		if ( i > 0 ) :
			tdo_buffer[i-1] = dut.tdo.value
   
	# exit 1r
	set_cmd(dut,tms=True)
	await ClockCycles(dut.tck, 1)
	tdo_buffer[x-1] = dut.tdo.value

	# check bypass results, input should match output
	cocotb.log.debug("scan chain test\nfull buffers:")
	cocotb.log.debug("tdi[%d:0] %s",x-1, tdi_buffer)
	cocotb.log.debug("tdo[%d:0] %s",x-1, tdo_buffer)
	cocotb.log.debug("partial buffers:")
	cocotb.log.debug("tdi[%d:0]   %s",sc_length-1, tdi_buffer[sc_length-1:0])
	cocotb.log.debug("tdo[%d:%d] %s",sc_length*2-2,sc_length-1, tdo_buffer[sc_length*2-2:sc_length-1])
	assert(tdi_buffer[sc_length-1:0] == tdo_buffer[sc_length*2-2:sc_length-1]) 
	 
	# update dr
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

	# got back to idle
	set_cmd(dut,tms=False)
	await ClockCycles(dut.tck, 1)

 
