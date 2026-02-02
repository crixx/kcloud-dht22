from picozero import LED
from time import sleep

yellow = LED(13)

# type detection is wrong, so we would need to force it to be PWMLED
yellow.pulse(fade_in_time=2, fade_out_time=1, n=4, wait=True)   # pyright: ignore[reportAttributeAccessIssue]
    
yellow.off()
yellow.close()

print("LED pulsing finished.")