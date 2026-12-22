.PHONY: check
check:
	sh -n tools/build-djcmd.sh
	bash -n tools/build-kernel.sh
	bash -n tools/make-initramfs.sh
	sh -n boot/init
	sh -n config/network/lease
	sh -n config/x11/scummvm
	python3 -B -m unittest discover -s tests -v
