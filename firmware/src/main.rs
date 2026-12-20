#![no_std]
#![no_main]

extern crate esp_backtrace;
extern crate esp_bootloader_esp_idf;

use esp_hal::main;
use esp_hal::time::Instant;
use esp_println::println;

mod inferensi;
mod model;
mod vektor_acuan;

esp_bootloader_esp_idf::esp_app_desc!();

#[main]
fn main() -> ! {
    let _peripherals = esp_hal::init(esp_hal::Config::default());

    println!("\n=== UJI M4: ESP32-S3 D1 (432 fitur -> 12 kelas) ===");

    let mut cocok = 0usize;
    let mut max_diff = 0.0_f32;
    for v in vektor_acuan::VEKTOR_UJI.iter() {
        let h = inferensi::prediksi(&v.x);
        if h.label_idx == v.label_f32 {
            cocok += 1;
        }
        let mut diff_v = 0.0_f32;
        for k in 0..model::JUMLAH_KELAS {
            let d = (h.skor[k] - v.skor_f32[k]).abs();
            if d > diff_v {
                diff_v = d;
            }
            if d > max_diff {
                max_diff = d;
            }
        }
        println!(
            "VEC,{},{},{},{:.6}",
            v.idx, v.label_f32, h.label_idx, diff_v
        );
    }
    println!(
        "RINGKAS_ACUAN,cocok={}/{},max_diff={:.6e}",
        cocok,
        vektor_acuan::VEKTOR_UJI.len(),
        max_diff
    );

    let sampel = &vektor_acuan::VEKTOR_UJI[0].x;
    let n_iter: usize = 1000;
    let mut dur_us = [0u64; 1000];
    let mut sum_us: u64 = 0;
    let mut min_us: u64 = u64::MAX;
    let mut max_us: u64 = 0;

    for i in 0..n_iter {
        let t0 = Instant::now();
        let h = core::hint::black_box(inferensi::prediksi(core::hint::black_box(sampel)));
        let dt = t0.elapsed().as_micros();
        core::hint::black_box(h.label_idx);
        dur_us[i] = dt;
        sum_us += dt;
        if dt < min_us {
            min_us = dt;
        }
        if dt > max_us {
            max_us = dt;
        }
    }

    dur_us.sort_unstable();
    let median_us = dur_us[n_iter / 2];
    let p95_us = dur_us[(n_iter * 95) / 100];
    let mean_us = sum_us as f32 / n_iter as f32;

    println!(
        "LATENSI_US,n={},min={},mean={:.2},median={},p95={},max={}",
        n_iter, min_us, mean_us, median_us, p95_us, max_us
    );
    println!("=== SELESAI ===");

    loop {
        core::hint::spin_loop();
    }
}
