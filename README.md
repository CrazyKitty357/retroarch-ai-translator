# Retroarch AI Translator

A locally hostable translation service for Retroarch that uses AI (Vision-Capable Multi Modal Large Language Models).

![A two story house from the hit japanese visual novel video game from the Sega Dreamcast; Happy Breeding](assets/readme/image.png)

the translator in action  

## Backstory
Retroarch has built-in "AI" translation/screen reading tools, this was made before the widespread usage of LLMs (added in retroarch release 1.8.9, [here's a blog post talking about it](https://web.archive.org/web/20260218023131/https://www.retroarch.net/2020/06/retroarch-189-released.html)). The options that are recommended by libretro all require a paid API key ([taken from this article](https://web.archive.org/web/20260729154016/https://www.retroarch.net/2020/01/retroarch-ai-service.html)). I made this because I didn't want to pay money or constantly have my phone out using google lens to translate text while I play out of region games.

Older versions of this project used tessaract and argostranslate to do the job but I ultimately setteled with MMLLMs because it blew my expectations out of the water (my bar was on the floor and it somehow got on par with google translate).

## Setting up and running the server
1. Copy config-example.json to config.json `cp config-example.json config.json`

2. Configure the server via editing config.json
    - The LLAMA_URL value uses completion endpoints, check your model provider's api docs for more details.
    - Online providers aren't supported currently due to the API key not being implemented

3. Set up a virtual environment `python -m venv venv/`

4. Activate the virtual environment `source venv/bin/activate`

5. Install the requirements `pip -r requirements.txt`

6. Run the server `python server.py`

## Setting up llama.cpp
1. Download llama.cpp `https://github.com/ggml-org/llama.cpp/wiki`
    - you can also [build from source](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md)

2. download a model ([here's the gemma 4 model I used during testing](https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF/blob/main/gemma-4-E2B-it-Q8_0.gguf))

3. download the model's mmproj ([here's gemma 4's](https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF/blob/main/mmproj-BF16.gguf)) **It has to be compatible with the model you just downloaded.**

4. run llama-server
```
./build/bin/llama-server -ngl 100 --mmproj "model_mmproj.gguf" --model "model.gguf" --port <whatever you want>
```

## Setting it up in retroarch
1. go to settings -> accessibility -> AI Service

2. enable "AI service"

3. change the AI Service Output to "Image Mode" (Speech and Narrator modes are currently unsupported)

4. Set "Source Language" to the game's language

5. Set "Target Language" to whatever language you want.

6. To use it in games hit F12 (or whatever keybind set in settings -> input -> hotkeys -> AI Service) to start translating. Once you get your translation hit F12 again to continue playing your game.

## Local Usage Recomendations
I recommend using a GPU with 8GB VRAM or more (this depends on the model you use gemma 3 used 7gb vram, while gemma 4 used 3.2gb vram), this was tested using an AMD Radeon RX 580 2048SP, I was using llama.cpp with Vulkan support enabled. The average translation speed for 1080p with my configuration is 17 seconds per screen, with better hardware and lower resolutions this can be drasticly decreased. The models used during testing were gemma-3-4b and gemma-4-e2b. Gemma 4 had closer translations to google translate.

## Model Provider Recommendations
As of the time of writing this (Fri Apr 17 09:38:11 AM EDT 2026) I have not used a model provider (chatgpt, google gemini, claude) with this project, so I can't validate if they work here or not. Based on the code if they have the chat completions api endpoint, have a similar schema and a vision based multimodal model it should just work.
