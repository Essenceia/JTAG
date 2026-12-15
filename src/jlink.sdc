# Copyright 2026, Julia Desmazes
# Timing info for my lovely little TAP *tap tap tap* 
# The Segger J-Link is officially the only JTAG probe in existence 
# now I don't actually know the timing for my own old probe model and 
# I also could not find it so I will assume it lines up with the edu mini v2 
#
# JTAG/SWD Interface, Timing 
# Target interface speed 	    Max. 4 MHz
# SWO sampling frequency     	Max. 4 MHz
# Data input rise time (Trdi) 	Trdi <= 20ns
# Data input fall time (Tfdi) 	Tfdi <= 20ns
# Data output rise time (Trdo) 	Trdo <= 10ns
# Data output fall time (Tfdo) 	Tfdo <= 10ns
# Clock rise time (Trc) 	    Trc <= 10ns
# Clock fall time (Tfc) 	    Tfc <= 10ns
 
# expecting env varaibles 
# TCK_PORT, TMS_PORT, TDI_PORT, TDO_PORT

set jtag_in_ports [list $::env(TMS_PORT) $::env(TDI_PORT)]

set jtag_out_ports $::env(TDO_PORT)

set tck_port $::env(TCK_PORT)

puts "\[INFO] JLink sdc, gotten ports tck:$tck_port in:$jtag_in_ports out:$jtag_out_ports"

# setup tck clk
set tck_name "tck"
set tck_clk_period 250 
 
puts "\[INFO] Creating jtag clock $tck_name driven from port $tck_port, period $tck_clk_period"
create_clock $tck_port -name $tck_name -period $tck_clk_period

set tck [get_clocks $tck_name] 

puts "\[INFO] Setting jtag clk uncertainty $::env(CLOCK_UNCERTAINTY_CONSTRAINT)" 
set_clock_uncertainty $::env(CLOCK_UNCERTAINTY_CONSTRAINT) $tck

# they told me my signal would be shit, much worst than what our default 
# constraint would assume, we have been warned
set_clock_transition -rise 10 $tck
set_clock_transition -fall 10 $tck
# very pesimistic 
set_input_delay -min 0 -clock $tck $jtag_in_ports
set_input_delay -max 20.0 -clock $tck $jtag_in_ports

set_output_delay 10.0 -clock $tck $jtag_out_ports 
 
# specify async between main digital clock and jtag clock
puts "\[INFO] Setting asyn between main and jtag clock groups" 
set clock_port [lindex $::env(CLOCK_PORT) 0]
set_clock_groups -asynchronous -group $clock_port -group $tck
 
