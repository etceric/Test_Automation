gnss_test_system/
├── instruments/
│   ├── __init__.py
│   ├── attenuator.py
│   └── vsg.py
├── config/
│   └── settings.py
└── main.py

The __init__.py file turns a regular directory into a Python package. 
This allows you to import modules from the package in a cleaner way.

Without __init__.py:
	# You would have to import like this:
	from instruments.attenuator import ProgrammableAttenuator
	from instruments.vsg import RohdeSchwarzSMBV100B

	# Or like this:
	import instruments.attenuator
	import instruments.vsg

	atten = instruments.attenuator.ProgrammableAttenuator(...)

With __init__.py:
	# You can import much more cleanly:
	from instruments import ProgrammableAttenuator, RohdeSchwarzSMBV100B

	# Usage
	atten = ProgrammableAttenuator("USB0::...")
	vsg = RohdeSchwarzSMBV100B("TCPIP::...")

	atten.connect()
	vsg.connect()