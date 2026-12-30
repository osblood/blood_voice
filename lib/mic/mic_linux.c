#include <dlfcn.h>
#include <errno.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct _snd_pcm snd_pcm_t;
typedef int (*blood_snd_pcm_open_fn)(snd_pcm_t **, const char *, int, int);
typedef int (*blood_snd_pcm_set_params_fn)(snd_pcm_t *, int, int, unsigned int, unsigned int, int, unsigned int);
typedef long (*blood_snd_pcm_readi_fn)(snd_pcm_t *, void *, unsigned long);
typedef int (*blood_snd_pcm_prepare_fn)(snd_pcm_t *);
typedef int (*blood_snd_pcm_recover_fn)(snd_pcm_t *, int, int);
typedef int (*blood_snd_pcm_close_fn)(snd_pcm_t *);

typedef struct {
    void *lib;
    snd_pcm_t *pcm;
    blood_snd_pcm_readi_fn readi;
    blood_snd_pcm_prepare_fn prepare;
    blood_snd_pcm_recover_fn recover;
    blood_snd_pcm_close_fn close;
} blood_mic_linux_t;

int32_t blood_mic_linux_start(uint32_t rate, uint64_t *out_handle) {
    if (!out_handle || rate == 0) {
        return -EINVAL;
    }
    *out_handle = 0;

    void *lib = dlopen("libasound.so.2", RTLD_LAZY | RTLD_LOCAL);
    if (!lib) {
        return -1;
    }

    blood_snd_pcm_open_fn p_open = (blood_snd_pcm_open_fn)dlsym(lib, "snd_pcm_open");
    blood_snd_pcm_set_params_fn p_set = (blood_snd_pcm_set_params_fn)dlsym(lib, "snd_pcm_set_params");
    blood_snd_pcm_readi_fn p_readi = (blood_snd_pcm_readi_fn)dlsym(lib, "snd_pcm_readi");
    blood_snd_pcm_prepare_fn p_prepare = (blood_snd_pcm_prepare_fn)dlsym(lib, "snd_pcm_prepare");
    blood_snd_pcm_recover_fn p_recover = (blood_snd_pcm_recover_fn)dlsym(lib, "snd_pcm_recover");
    blood_snd_pcm_close_fn p_close = (blood_snd_pcm_close_fn)dlsym(lib, "snd_pcm_close");
    if (!p_open || !p_set || !p_readi || !p_prepare || !p_close) {
        dlclose(lib);
        return -2;
    }

    static const char *const devs[] = {"default", "pulse", "pipewire"};
    snd_pcm_t *pcm = NULL;
    int last_err = -1;
    for (size_t i = 0; i < sizeof(devs) / sizeof(devs[0]); i++) {
        snd_pcm_t *cand = NULL;
        // SND_PCM_STREAM_CAPTURE = 1, SND_PCM_NONBLOCK = 1
        int err = p_open(&cand, devs[i], 1, 1);
        if (err < 0) {
            last_err = err;
            continue;
        }
        // SND_PCM_FORMAT_S16_LE = 2, SND_PCM_ACCESS_RW_INTERLEAVED = 3, 1 ch, soft_resample = 1, 50ms latency
        err = p_set(cand, 2, 3, 1, (unsigned int)rate, 1, 50000);
        if (err < 0) {
            last_err = err;
            p_close(cand);
            continue;
        }
        pcm = cand;
        break;
    }

    if (!pcm) {
        dlclose(lib);
        return last_err < 0 ? (int32_t)last_err : -1;
    }

    blood_mic_linux_t *m = (blood_mic_linux_t *)calloc(1, sizeof(*m));
    if (!m) {
        p_close(pcm);
        dlclose(lib);
        return -ENOMEM;
    }
    m->lib = lib;
    m->pcm = pcm;
    m->readi = p_readi;
    m->prepare = p_prepare;
    m->recover = p_recover;
    m->close = p_close;
    *out_handle = (uint64_t)(uintptr_t)m;
    return 0;
}

int32_t blood_mic_linux_take(uint64_t handle, int16_t *dst, uint32_t max_frames) {
    if (!handle || !dst || max_frames == 0) {
        return 0;
    }
    blood_mic_linux_t *m = (blood_mic_linux_t *)(uintptr_t)handle;
    long r = m->readi(m->pcm, dst, (unsigned long)max_frames);
    if (r > 0) {
        return (int32_t)r;
    }
    if (r == -EAGAIN) {
        return 0;
    }
    if (r < 0) {
        int rec = m->recover ? m->recover(m->pcm, (int)r, 1) : ((r == -EPIPE) ? m->prepare(m->pcm) : (int)r);
        if (rec >= 0) {
            r = m->readi(m->pcm, dst, (unsigned long)max_frames);
            if (r > 0) {
                return (int32_t)r;
            }
        }
    }
    return 0;
}

void blood_mic_linux_stop(uint64_t handle) {
    if (!handle) {
        return;
    }
    blood_mic_linux_t *m = (blood_mic_linux_t *)(uintptr_t)handle;
    if (m->pcm && m->close) {
        m->close(m->pcm);
    }
    if (m->lib) {
        dlclose(m->lib);
    }
    free(m);
}
