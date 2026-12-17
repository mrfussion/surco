.PHONY: check
check:
	bash -n tools/build-kernel.sh
	bash -n tools/make-initramfs.sh
	sh -n boot/init
	sh -n config/network/lease
	python3 -B -m unittest discover -s tests -v
