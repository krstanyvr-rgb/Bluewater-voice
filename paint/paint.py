# Paints pictures from words on a free GitHub machine (no graphics card), for Bluewater video backgrounds.
# Models are open and allow commercial use: SSD-1B (Segmind, Apache 2.0) first, DreamShaper 8 (OpenRAIL-M) as the fallback.
#   python paint/paint.py paint/<job>.json      job = { "pictures": [{ "name", "prompt", "seed" }] }
import json, sys, os, time, torch
job = json.load(open(sys.argv[1])); os.makedirs('paint/out', exist_ok=True)
NEG = 'text, watermark, logo, blurry, low quality, deformed'
def ssd():
    from diffusers import StableDiffusionXLPipeline, LCMScheduler
    p = StableDiffusionXLPipeline.from_pretrained('segmind/SSD-1B', torch_dtype=torch.float32, use_safetensors=True)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights('latent-consistency/lcm-lora-ssd-1b'); p.fuse_lora()
    return p, 768, 1344, 'SSD-1B'
def ds():
    from diffusers import StableDiffusionPipeline, LCMScheduler
    p = StableDiffusionPipeline.from_pretrained('Lykon/dreamshaper-8', torch_dtype=torch.float32, safety_checker=None)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights('latent-consistency/lcm-lora-sdv1-5'); p.fuse_lora()
    return p, 512, 896, 'DreamShaper 8'
try: pipe, W, H, name = ssd()
except Exception as e:
    print('first model failed:', repr(e)[:300], flush=True); pipe, W, H, name = ds()
log = []
for pic in job['pictures']:
    t0 = time.time(); g = torch.Generator().manual_seed(int(pic.get('seed', 1)))
    img = pipe(prompt=pic['prompt'], negative_prompt=NEG, num_inference_steps=6, guidance_scale=1.5, width=W, height=H, generator=g).images[0]
    img.save('paint/out/%s.jpg' % pic['name'], quality=92); log.append({'name': pic['name'], 'model': name, 'seconds': round(time.time() - t0), 'size': [W, H]}); print(log[-1], flush=True)
json.dump(log, open('paint/out/%s.log.json' % os.path.basename(sys.argv[1])[:-5], 'w'), indent=1)
