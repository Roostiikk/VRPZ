"""Modular ECG signal loading, preprocessing, analysis, and filtering utilities."""

import csv
import io
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyedflib
from scipy.signal import butter, filtfilt, find_peaks
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

plt.switch_backend("Agg")


DEFAULT_DB_URL = "postgresql+psycopg2://python_lect:python@127.0.0.1:5432/adfed"


def get_postgres_engine(db_url: str = DEFAULT_DB_URL) -> Engine:
    """Create SQLAlchemy engine for the adfed PostgreSQL database."""
    return create_engine(db_url, pool_pre_ping=True)


def read_edf_dataframe(edf_path: Path) -> Tuple[pd.DataFrame, float]:
    """Read an EDF signal file into a pandas DataFrame with a timestamp column."""
    reader = pyedflib.EdfReader(str(edf_path))
    try:
        n_signals = reader.signals_in_file
        labels = reader.getSignalLabels()
        sample_rate = float(reader.getSampleFrequency(0))
        matrix = np.column_stack([reader.readSignal(idx) for idx in range(n_signals)])
    finally:
        reader.close()

    df = pd.DataFrame(matrix, columns=labels)
    df["timestamp"] = df.index.to_numpy(dtype=np.float64) / sample_rate
    return df, sample_rate


def _psql_copy_insert(table, conn, keys, data_iter) -> None:
    """Fast PostgreSQL COPY FROM STDIN method compatible with pandas.to_sql."""
    dbapi_conn = conn.connection
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerows(data_iter)
    buf.seek(0)
    cols = ", ".join(f'"{k}"' for k in keys)
    sql = f"COPY {table.name} ({cols}) FROM STDIN WITH CSV"
    with dbapi_conn.cursor() as cur:
        cur.copy_expert(sql=sql, file=buf)


def upload_edf_directory(
    dataset_dir: Path,
    engine: Engine,
    table_prefix: str = "ecg_",
) -> Dict[str, int]:
    """Read all *.edf files in dataset_dir and store each as a PostgreSQL table."""
    uploaded: Dict[str, int] = {}
    for edf_file in sorted(dataset_dir.glob("*.edf")):
        df, _ = read_edf_dataframe(edf_file)
        table_name = f"{table_prefix}{edf_file.stem}"
        df.to_sql(
            table_name,
            con=engine,
            if_exists="replace",
            index=False,
            method=_psql_copy_insert,
        )
        uploaded[table_name] = len(df)
    return uploaded


def clean_and_enrich_ecg(df_raw: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    """Replace infinite values with NaN, count missingness, drop NaNs, add Abdomen_mean."""
    df = df_raw.replace([np.inf, -np.inf], np.nan)
    missing_counts = df.isna().sum()
    df = df.dropna().copy()
    abdomen_cols = ["Abdomen_1", "Abdomen_2", "Abdomen_3", "Abdomen_4"]
    df["Abdomen_mean"] = df[abdomen_cols].mean(axis=1)
    return df, missing_counts


def normalize_channels(signal_matrix: np.ndarray) -> np.ndarray:
    """Scale each channel column independently to the [-1, 1] interval."""
    col_min = signal_matrix.min(axis=0)
    col_max = signal_matrix.max(axis=0)
    span = np.where((col_max - col_min) == 0, 1.0, col_max - col_min)
    return 2.0 * (signal_matrix - col_min) / span - 1.0


def detect_r_peaks(
    direct_signal: np.ndarray,
    fs: float = 1000.0,
    min_distance_sec: float = 0.28,
    prominence: float = 0.25,
) -> np.ndarray:
    """Detect R-peaks in normalized Direct_1 signal using scipy.signal.find_peaks."""
    min_samples = max(1, int(min_distance_sec * fs))
    peaks, _ = find_peaks(direct_signal, distance=min_samples, prominence=prominence)
    return peaks


def apply_butterworth_lowpass(
    signal: np.ndarray,
    cutoff_hz: float = 50.0,
    fs: float = 1000.0,
    order: int = 4,
) -> Tuple[np.ndarray, np.ndarray]:
    """Apply zero-phase Butterworth low-pass filter and return (low_freq, high_freq)."""
    nyquist = 0.5 * fs
    normalized_cutoff = cutoff_hz / nyquist
    b_coef, a_coef = butter(order, normalized_cutoff, btype="low", analog=False)
    low_freq = filtfilt(b_coef, a_coef, signal)
    high_freq = signal - low_freq
    return low_freq, high_freq


def save_rpeaks_and_sine_plot(
    time_s: np.ndarray,
    norm_direct: np.ndarray,
    r_peaks: np.ndarray,
    out_path: Path,
    fs: float = 1000.0,
) -> None:
    """Save 2-panel comparison: detected R-peaks (0-5 s) and 5 Hz reference sine wave."""
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 6.8), dpi=160)

    mask_5s = time_s <= 5.0
    peaks_5s = r_peaks[time_s[r_peaks] <= 5.0]
    axes[0].plot(
        time_s[mask_5s],
        norm_direct[mask_5s],
        color="#0f4c81",
        lw=1.1,
        label="Direct_1 (norm)",
    )
    axes[0].scatter(
        time_s[peaks_5s],
        norm_direct[peaks_5s],
        color="#d62828",
        s=32,
        zorder=4,
        label=f"R-піки (всього {len(r_peaks)})",
    )
    axes[0].set_title("Виявлені R-піки сигналу Direct_1 (перші 5 секунд)")
    axes[0].set_xlabel("Час, с")
    axes[0].set_ylabel("Норм. амплітуда")
    axes[0].grid(alpha=0.3)
    axes[0].legend(loc="upper right")

    t_2s = np.linspace(0.0, 2.0, int(2.0 * fs), endpoint=False)
    sine_wave = np.sin(2.0 * np.pi * 5.0 * t_2s)
    axes[1].plot(
        t_2s,
        norm_direct[: len(t_2s)],
        color="#0f4c81",
        lw=1.0,
        alpha=0.85,
        label="Direct_1 (norm)",
    )
    axes[1].plot(
        t_2s,
        sine_wave,
        color="#f77f00",
        lw=1.3,
        linestyle="--",
        label="Синусоїда 5 Гц",
    )
    axes[1].set_title("Порівняння ЕКГ-каналу Direct_1 із гармонійною синусоїдою (0–2 с)")
    axes[1].set_xlabel("Час, с")
    axes[1].set_ylabel("Амплітуда")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right")

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


def save_all_channels_plot(df: pd.DataFrame, out_path: Path) -> None:
    """Plot Direct_1 and all four abdominal channels over the full recording."""
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 7.2), dpi=160, sharex=True)

    axes[0].plot(df["timestamp"], df["Direct_1"], color="#1d3557", lw=0.7, label="Direct_1")
    axes[0].set_title("Прямий ЕКГ-сигнал плода (Direct_1)")
    axes[0].set_ylabel("Напруга, мкВ")
    axes[0].grid(alpha=0.3)
    axes[0].legend(loc="upper right")

    palette = ["#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]
    for idx, col in enumerate(["Abdomen_1", "Abdomen_2", "Abdomen_3", "Abdomen_4"]):
        axes[1].plot(df["timestamp"], df[col], color=palette[idx], lw=0.6, alpha=0.85, label=col)
    axes[1].set_title("Абдомінальні канали (Abdomen_1 – Abdomen_4)")
    axes[1].set_xlabel("Час, с")
    axes[1].set_ylabel("Напруга, мкВ")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right", ncol=4)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


def save_abdomen4_segment_plot(
    time_seg: np.ndarray, sig_seg: np.ndarray, out_path: Path
) -> None:
    """Plot the first 2000 samples (2 seconds) of Abdomen_4."""
    fig, ax = plt.subplots(figsize=(11.5, 4.0), dpi=160)
    ax.plot(time_seg, sig_seg, color="#2a9d8f", lw=1.2, label="Abdomen_4 (N=2000)")
    ax.set_title("Перші 2000 точок абдомінального сигналу Abdomen_4 (0–2 с)")
    ax.set_xlabel("Час, с")
    ax.set_ylabel("Напруга, мкВ")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


def save_butterworth_plots(
    time_seg: np.ndarray,
    raw_seg: np.ndarray,
    low_freq: np.ndarray,
    high_freq: np.ndarray,
    out_overlay: Path,
    out_components: Path,
) -> None:
    """Generate both Butterworth filtering charts."""
    fig1, ax1 = plt.subplots(figsize=(11.5, 4.3), dpi=160)
    ax1.plot(time_seg, raw_seg, color="#264653", lw=1.2, alpha=0.85, label="Оригінал Abdomen_4")
    ax1.plot(
        time_seg,
        high_freq,
        color="#e63946",
        lw=1.0,
        alpha=0.9,
        label="Високочастотна складова (high_freq)",
    )
    ax1.set_title("Abdomen_4 та високочастотна складова (Баттерворт, порядок 4, fc=50 Гц)")
    ax1.set_xlabel("Час, с")
    ax1.set_ylabel("Амплітуда, мкВ")
    ax1.grid(alpha=0.3)
    ax1.legend(loc="upper right")
    fig1.tight_layout()
    out_overlay.parent.mkdir(parents=True, exist_ok=True)
    fig1.savefig(out_overlay)
    plt.close(fig1)

    fig2, axes = plt.subplots(2, 1, figsize=(11.5, 6.2), dpi=160, sharex=True)
    axes[0].plot(
        time_seg,
        low_freq,
        color="#1d3557",
        lw=1.2,
        label="Низькочастотна (low_freq <= 50 Гц)",
    )
    axes[0].set_title("Низькочастотна компонента після фільтрації")
    axes[0].set_ylabel("Амплітуда, мкВ")
    axes[0].grid(alpha=0.3)
    axes[0].legend(loc="upper right")

    axes[1].plot(
        time_seg,
        high_freq,
        color="#d62828",
        lw=1.0,
        label="Високочастотна (high_freq = signal - low_freq)",
    )
    axes[1].set_title("Високочастотна компонента сигналу")
    axes[1].set_xlabel("Час, с")
    axes[1].set_ylabel("Амплітуда, мкВ")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right")
    fig2.tight_layout()
    fig2.savefig(out_components)
    plt.close(fig2)


def list_public_tables(engine: Engine) -> List[str]:
    """Return sorted list of table names in PostgreSQL public schema."""
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT tablename FROM pg_tables "
                "WHERE schemaname = 'public' ORDER BY tablename;"
            )
        ).fetchall()
    return [r[0] for r in rows]
