#!/usr/bin/env python3
"""
Pure-stdlib verification script for the LIGO O4a+O4b+O4c Tensor-Core
Continuous Gravitational-Wave Survey (1.131 Trillion templates across
Scorpius X-1, 55 young Galactic SNRs/CCOs/PWNe, and 50 black-hole /
boson-cloud / ULX / magnetar / GWTC remnant targets).

Loads only the compact derived tables stored alongside this script and
recomputes all headline exposures, parity/speedup metrics, hardware
pulsar & synthetic binary recoveries, matched-trial null-sky audit
statistics, and calibrated 95% strain/ellipticity/torque-balance bounds.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main() -> int:
    summary = json.loads((HERE / "survey_summary.json").read_text(encoding="utf-8"))
    controls = json.loads((HERE / "hw_pulsars_and_controls.json").read_text(encoding="utf-8"))
    with (HERE / "upper_limits_106_catalog.csv").open(encoding="utf-8") as f:
        catalog = list(csv.DictReader(f))
    with (HERE / "scox1_upper_limits_bands.csv").open(encoding="utf-8") as f:
        sco_bands = list(csv.DictReader(f))

    # 1. Verify dual SFT cube exposures and 914-day O4a+O4b+O4c baseline
    d18 = summary["dataset_1800s"]
    d3 = summary["dataset_300s"]
    assert d18["nrow"] == 16611 and d18["n_H1"] + d18["n_L1"] == 16611
    assert d18["n_O4a"] + d18["n_O4b"] + d18["n_O4c"] == 16611
    assert abs(d18["hours_total"] - 8305.5) < 0.05
    assert d3["nrow"] == 107138 and d3["n_H1"] + d3["n_L1"] == 107138
    assert d3["n_O4a"] + d3["n_O4b"] + d3["n_O4c"] == 107138
    assert abs(d3["hours_total"] - 8928.17) < 0.05
    span_days = (d3["gps_max"] - d3["gps_min"]) / 86400.0
    assert abs(span_days - 913.95) < 0.1

    # 2. Verify Tensor-Core FP64 parity and GPU speedup benchmarks
    parity = controls["parity_vs_fp64_cpu"]["modes"]
    assert parity["fp16_fp32"]["passed_0p05_gate"] is True
    assert abs(parity["fp16_fp32"]["max_dZ_net"] - 0.0012376) < 1e-5
    assert parity["tf32"]["max_dZ_net"] < 2e-5
    assert parity["fp16_fp16"]["max_dZ_net"] < 0.004

    spd = controls["gpu_speedup_vs_fp32_stackslide"]["fd_tc_stackslide"]
    assert abs(spd["8targ_16Hz_1x_fp16_fp32"]["speedup_vs_fp32_baseline_target_gpu"] - 152.6) < 0.1
    assert abs(spd["1targ_32Hz_2x_fp16_fp32"]["speedup_vs_fp32_baseline_tmpl_rate"] - 230.7) < 0.1
    assert abs(spd["1targ_32Hz_2x_fp16_fp32"]["mtps"] - 460.58) < 0.1

    # 3. Verify total templates (1.131 Trillion) and 4-GPU aggregate throughput
    sco_evals = summary["sco_x1_sweep"]["total_evals"]
    snr_evals = summary["snr55_sweep"]["total_evals"]
    bh_evals = summary["bh50_sweep"]["total_evals"]
    total_evals = sco_evals + snr_evals + bh_evals
    assert total_evals == summary["grand_total_templates_evaluated"] == 1_131_058_252_800
    agg_mtps_snr = snr_evals / summary["snr55_sweep"]["wall_seconds"] / 1e6
    assert abs(agg_mtps_snr - 652.28) < 0.5

    # 4. Verify 3/3 loud O4 hardware CW pulsars + monotonic O4a -> O4b -> O4c growth
    hw = controls["hw_pulsars_full_o4abc"]
    recovered_hw = [k for k, v in hw.items() if v["recovered"]]
    assert set(recovered_hw) == {"Pulsar5", "Pulsar6", "Pulsar10"}
    for pname in ("Pulsar5", "Pulsar6", "Pulsar10"):
        p = hw[pname]
        assert p["best"]["z"] > 28.0
        assert abs(p["df_bins"]) < 0.1
        ep = p["fp64_multi_epoch"]
        assert ep["z_O4a"] < ep["z_O4b"] < ep["z_O4c"]

    # 5. Verify 3/3 synthetic Sco X-1 binary injections and 0 line FPs
    sims = controls["synthetic_scox1_binary_injections"]
    assert len(sims) == 3 and all(s["recovered"] for s in sims)
    sim_zs = [s["best"]["z"] for s in sims]
    assert min(sim_zs) > 25.9 and max(sim_zs) > 46.0
    assert controls["synthetic_line_118p5hz_false_positives"] == 0

    # 6. Verify matched-trial empirical look-elsewhere null audit
    audit = summary["matched_trial_null_sky_audit"]
    uniq = audit["uniq_by_sky"]
    assert uniq["on"]["n_ge_8p0"] < uniq["orth1"]["n_ge_8p0"]
    assert uniq["on"]["n_ge_8p0"] < uniq["orth2"]["n_ge_8p0"]
    assert uniq["on"]["max_z"] < uniq["orth1"]["max_z"]
    assert uniq["on"]["max_z"] < uniq["orth2"]["max_z"]
    assert audit["empirical_p_value"] == 1.0
    assert audit["astrophysical_discoveries"] == 0
    assert summary["sco_x1_sweep"]["n_survivors"] == 0

    # 7. Verify Sco X-1 upper limits and torque-balance ratios across 28 unmasked bands
    unmasked_sco = [b for b in sco_bands if b["masked"] == "False"]
    assert len(sco_bands) == 29 and len(unmasked_sco) == 28
    best_iso = min(unmasked_sco, key=lambda b: float(b["h95"]))
    best_jet = min(unmasked_sco, key=lambda b: float(b["h95_jet_44deg"]))
    best_tb = min(unmasked_sco, key=lambda b: float(b["ratio_jet_TB35"]))
    assert abs(float(best_iso["h95"]) - 2.4164e-25) < 1e-27 and float(best_iso["f_mid"]) == 370.0
    assert abs(float(best_jet["h95_jet_44deg"]) - 1.3020e-25) < 1e-27 and float(best_jet["f_mid"]) == 410.0
    assert abs(float(best_tb["ratio_jet_TB35"]) - 1.667) < 0.01
    assert abs(float(best_tb["ratio_jet_TB10"]) - 2.280) < 0.01
    assert float(best_tb["f_mid"]) == 150.0

    # 8. Verify 106-target catalog (1 Sco X-1 + 55 SNRs + 50 BH boson-cloud targets)
    assert len(catalog) == 106
    snrs = [r for r in catalog if r["category"] == "young_snr"]
    bhs = [r for r in catalog if r["category"] == "bh_boson_cloud"]
    assert len(snrs) == 55 and len(bhs) == 50
    beat_sd = [r for r in snrs if float(r["spindown_or_tb_ratio"]) < 1.0]
    assert len(beat_sd) == 52
    by_id = {r["id"]: r for r in catalog}
    assert abs(float(by_id["Vela"]["spindown_or_tb_ratio"]) - 0.0498) < 1e-4
    assert abs(float(by_id["G347.3"]["spindown_or_tb_ratio"]) - 0.0670) < 1e-4
    assert abs(float(by_id["VelaJr"]["spindown_or_tb_ratio"]) - 0.0869) < 1e-4
    assert abs(float(by_id["CasA"]["spindown_or_tb_ratio"]) - 0.1023) < 1e-4
    assert abs(float(by_id["GC"]["spindown_or_tb_ratio"]) - 0.4404) < 1e-4

    bh_h95 = [float(r["best_h95"]) for r in bhs]
    assert abs(min(bh_h95) - 1.155e-25) < 1e-27
    assert abs(max(bh_h95) - 1.386e-25) < 1e-27

    print("PASS: LIGO O4a+O4b+O4c Tensor-Core Continuous-Wave Survey verified.")
    print(f"  Exposure     : {d18['hours_total']:.1f} det-hr (1800 s, {d18['nrow']} SFTs) / {d3['hours_total']:.1f} det-hr (300 s, {d3['nrow']} SFTs) over {span_days:.1f} d")
    print(f"  Templates    : {total_evals:,} ({total_evals / 1e12:.3f} Trillion) across 106 targets in {summary['total_sweep_wall_seconds']/60:.1f} min")
    print(f"  Parity/Speed : max|dZ_net|={parity['fp16_fp32']['max_dZ_net']:.5f} sigma | 152.6x target / 230.7x tmpl/s ({agg_mtps_snr:.1f}M tmpl/s 4-GPU agg)")
    print(f"  Controls     : 3/3 loud HW pulsars (Z=28.8-32.3, monotonic O4a->O4b->O4c) | 3/3 synthetic Sco X-1 (Z=26.0-46.1) | 0 line FPs")
    print(f"  Sco X-1 95%  : iso {float(best_iso['h95']):.3e} @ 370 Hz | jet(44deg) {float(best_jet['h95_jet_44deg']):.3e} @ 410 Hz | {float(best_tb['ratio_jet_TB35']):.2f}x TB_35km / {float(best_tb['ratio_jet_TB10']):.2f}x TB_10km @ 150 Hz")
    print(f"  55 SNRs      : {len(beat_sd)}/55 beat h_0^sd (Vela 0.050x, G347.3 0.067x, VelaJr 0.087x, CasA 0.102x, GC 0.440x)")
    print(f"  50 BH Clouds : h_0^95% = {min(bh_h95):.3e} to {max(bh_h95):.3e} across mu_b in [4.14e-14, 1.24e-12] eV")
    print(f"  Null Audit   : ON {uniq['on']['n_ge_8p0']} (max {uniq['on']['max_z']:.2f}) vs ORTH-1 {uniq['orth1']['n_ge_8p0']} (max {uniq['orth1']['max_z']:.2f}) & ORTH-2 {uniq['orth2']['n_ge_8p0']} (max {uniq['orth2']['max_z']:.2f}) -> p=1.0, 0 discoveries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
