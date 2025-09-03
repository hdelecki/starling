import time
import numpy as np
import astropy.time as atime

from astropy.io import fits
from datetime import datetime, timezone
from pathlib import Path
from picamera2 import Picamera2


def sample_offset():
    mono_ns = time.clock_gettime_ns(time.CLOCK_MONOTONIC_RAW)
    real_ns = time.clock_gettime_ns(time.CLOCK_REALTIME)
    offset_ns = real_ns - mono_ns
    return offset_ns


class Camera:
    
    def __init__(self, config):
        self.config = config
        self.controls = config.get("controls", {})
        self.stream = config.get("stream", "main")
        self.filetype = config.get("filetype", "jpg")

        #{"size": (4656, 3496)}
        picamera = Picamera2()
        capture_config = picamera.create_still_configuration()
        picamera.configure(capture_config)
        picamera.set_controls(self.controls)
        self.picamera = picamera

    def start(self):
        self.picamera.start()

    def stop(self):
        self.picamera.stop()

    def capture(self, output_dir):
        """Capture image and save to file (jpg, png, or fits)."""
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"capture_{timestamp}.{self.filetype.lower()}"

        if self.filetype.lower() == "fits":
            return self.capture_fits(filename)
        else:
            return self.picamera.capture_file(filename, name=self.stream)

    def capture_file(self, filename):
        return self.picamera.capture_file(filename, name=self.config.stream)

    def capture_array(self):
        return self.picamera.capture_array(name=self.config.stream)

    def capture_fits(self, filename):
        offset_1 = sample_offset()

        request = self.picamera.capture_request()
        img_data = request.make_array(self.stream)
        metadata = request.get_metadata()
        request.release()

        offset_2 = sample_offset()
        offset_ns = (offset_1 + offset_2) / 2

        # Extract metadata
        timestamp_ns = metadata["SensorTimestamp"]
        exposure_time_us = metadata["ExposureTime"]

        # Compute times in ns
        start_time_ns = timestamp_ns
        end_time_ns = start_time_ns + (exposure_time_us * 1000)
        mid_time_ns = start_time_ns + (exposure_time_us * 1000) // 2

        # Apply offset -> UTC times
        utc_start_timestamp_ns = start_time_ns + offset_ns
        utc_end_timestamp_ns = end_time_ns + offset_ns
        utc_mid_timestamp_ns = mid_time_ns + offset_ns

        # Convert to astropy Time objects
        utc_start = atime.Time(utc_start_timestamp_ns / 1e9, format="unix", scale="utc", precision=6)
        utc_end   = atime.Time(utc_end_timestamp_ns / 1e9, format="unix", scale="utc", precision=6)
        utc_mid   = atime.Time(utc_mid_timestamp_ns / 1e9, format="unix", scale="utc", precision=6)

        # Exposure duration in seconds
        exptime = exposure_time_us / 1e6

        # Build FITS HDU with header
        hdu = fits.PrimaryHDU(img_data)
        hdr = hdu.header
        hdr["EXPSTART"] = (utc_start.mjd, "Exposure start time (MJD)")
        hdr["EXPEND"]   = (utc_end.mjd, "Exposure end time (MJD)")
        hdr["EXPTIME"]  = (exptime, "[s] Total exposure time")
        hdr["MJD-OBS"]  = (utc_mid.mjd, "Exposure midpoint (MJD)")
        hdr["DATE-OBS"] = (utc_start.isot + "Z", "UTC start time of exposure")

        filename = Path(filename)
        hdu.writeto(filename, overwrite=True)

        return filename