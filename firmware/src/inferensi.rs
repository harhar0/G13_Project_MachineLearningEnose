use crate::model::{
    BIAS, BOBOT_Q, BOBOT_SKALA, FITUR_RERATA, FITUR_SKALA, JUMLAH_FITUR, JUMLAH_KELAS,
};

/// Hasil inferensi satu vektor fitur D1 (432 fitur -> 12 kelas).
pub struct HasilInferensi {
    pub label_idx: usize,
    pub skor: [f32; JUMLAH_KELAS],
}

/// Inferensi regresi logistik terkuantisasi (bobot i8, input/aktivasi f32).
pub fn prediksi(x: &[f32; JUMLAH_FITUR]) -> HasilInferensi {
    // 1. Standardisasi fitur menggunakan rerata & skala hasil latih
    let mut x_sc = [0.0_f32; JUMLAH_FITUR];
    for j in 0..JUMLAH_FITUR {
        x_sc[j] = (x[j] - FITUR_RERATA[j]) / FITUR_SKALA[j];
    }

    // 2. Hitung logit: (W_q * x_sc) * BOBOT_SKALA + BIAS
    let mut logits = [0.0_f32; JUMLAH_KELAS];
    let mut max_logit = f32::NEG_INFINITY;
    for k in 0..JUMLAH_KELAS {
        let mut acc = 0.0_f32;
        for j in 0..JUMLAH_FITUR {
            acc += (BOBOT_Q[k][j] as f32) * x_sc[j];
        }
        let z = acc * BOBOT_SKALA + BIAS[k];
        logits[k] = z;
        if z > max_logit {
            max_logit = z;
        }
    }

    // 3. Softmax stabil secara numerik + argmax
    let mut skor = [0.0_f32; JUMLAH_KELAS];
    let mut sum_exp = 0.0_f32;
    let mut label_idx = 0usize;
    let mut max_skor = f32::NEG_INFINITY;

    for k in 0..JUMLAH_KELAS {
        let e = libm::expf(logits[k] - max_logit);
        skor[k] = e;
        sum_exp += e;
    }
    for k in 0..JUMLAH_KELAS {
        skor[k] /= sum_exp;
        if skor[k] > max_skor {
            max_skor = skor[k];
            label_idx = k;
        }
    }

    HasilInferensi { label_idx, skor }
}