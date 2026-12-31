// One resident Pocket model per worker. Receive NUL-delimited fields so
// punctuation, newlines and UTF-8 delivery text survive without shell quoting.
#include "pocket.h"
#include "audio-io.h"
#include "ggml-backend.h"

#include <charconv>
#include <cstdlib>
#include <iostream>
#include <memory>

static int fail(const char *message) {
    std::cerr << message << " " << pt_last_error() << '\n';
    return 1;
}

int main(int argc, char **argv) {
    if (argc == 2 && std::string(argv[1]) == "--version") {
        std::cout << pt_version() << std::endl;
        return 0;
    }
    if (argc != 3) return fail("Expected model and voice directory");
    // GGML skips software Vulkan devices during normal enumeration.
    // Its manual device-index override bypasses that filter.
    unsetenv("GGML_VK_VISIBLE_DEVICES");
    pt_init_params init;
    pt_init_default_params(&init);
    init.model_path = argv[1];
    init.device = "Vulkan0";
    auto dev = ggml_backend_dev_by_name(init.device);
    if (!dev || (ggml_backend_dev_type(dev) != GGML_BACKEND_DEVICE_TYPE_GPU &&
                 ggml_backend_dev_type(dev) != GGML_BACKEND_DEVICE_TYPE_IGPU))
        return fail("Pocket TTS needs a hardware GPU on Vulkan0");
    std::unique_ptr<pt_context, decltype(&pt_free)> ctx(pt_init(&init), pt_free);
    if (!ctx) return fail("Cannot load Pocket TTS on Vulkan0");

    using Voice = std::unique_ptr<pt_voice, decltype(&pt_voice_free)>;
    Voice marv(nullptr, pt_voice_free), javert(nullptr, pt_voice_free);
    std::cout << pt_version() << " Vulkan0 " << ggml_backend_dev_description(dev) << std::endl;
    std::string id, role, seed, text;
    while (std::getline(std::cin, id, '\0')) {
        if (id.empty() || id.find_first_not_of("0123456789") != std::string::npos ||
            !std::getline(std::cin, role, '\0') || (role != "marv" && role != "javert") ||
            !std::getline(std::cin, seed, '\0') || !std::getline(std::cin, text, '\0') || text.empty())
            return fail("Invalid Pocket TTS request");
        auto &voice = role == "marv" ? marv : javert;
        if (!voice) {
            auto path = std::string(argv[2]) + "/" + role + ".safetensors";
            voice.reset(pt_voice_load(ctx.get(), path.c_str(), 30.0f));
            if (!voice) return fail("Cannot load Pocket voice");
        }
        pt_tts_params params;
        pt_tts_default_params(&params);
        const auto end = seed.data() + seed.size();
        const auto parsed = std::from_chars(seed.data(), end, params.seed);
        if (parsed.ec != std::errc{} || parsed.ptr != end || params.seed == UINT32_MAX)
            return fail("Invalid Pocket TTS seed");
        params.voice = voice.get();
        params.text = text.c_str();
        params.temperature = 0.3f;
        pt_audio audio{};
        if (pt_synthesize(ctx.get(), &params, &audio) != PT_STATUS_OK)
            return fail("Pocket synthesis failed");
        bool ok = audio.channels == 1 && audio.n_samples > 0 &&
            audio_write_wav((id + ".wav").c_str(), audio.samples, audio.n_samples, audio.sample_rate, WAV_S16);
        pt_audio_free(&audio);
        if (!ok) return fail("Cannot write mono WAV");
        std::cout << id << std::endl;
    }
    return std::cin.eof() ? 0 : 1;
}
