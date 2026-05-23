import tifffile
from dataclasses import dataclass

@dataclass
class ExperimentConfig:
    """Конфигурация параметров, которых нет в метаданных микроскопа"""
    carbon_fibers: str = "no"
    shift_calibration: str = "without calibrated (10 units per stretch)"
    fluorescent_dye: str = "Fluo-8"
    solution: str = "NormalTyrode (140 mM NaCl, 5.4 mM KCl, 1.8 mM CaCl2 dihydrate)"
    extra_drug: str = "no (control solution)"
    temperature: float = 36.0
    pacing_rate_hz: float = 1.0
    measurements_target: str = "LV" # Поменяйте на LA, если по умолчанию нужно LA

# Словарь для безопасного переименования фильтров
BEAM_SPLITTER_ALIASES = {
    "HT": "MBS",
    "HT_InVis": "MBS_InVis"
}

def generate_lsm_template(file_path: str, config: ExperimentConfig = None):
    if config is None:
        config = ExperimentConfig()

    with tifffile.TiffFile(file_path) as tif:
        lsm = tif.lsm_metadata
        if not lsm:
            print("No LSM metadata found in this file.")
            return

        scan_info = lsm.get('ScanInformation', {})
        tracks = scan_info.get('Tracks', [{}])
        track1 = tracks[0] if tracks else {}
        detectors = track1.get('DetectionChannels', [])
        
        # --- Базовые размерности ---
        dim_x = lsm.get('DimensionX', 0)
        dim_y = lsm.get('DimensionY', 0)
        
        width_um = dim_x * lsm.get('VoxelSizeX', 0) * 1e6
        height_um = dim_y * lsm.get('VoxelSizeY', 0) * 1e6

        # --- Динамический разбор каналов ---
        channels_data = {
            'Ch1': {'gain': 0, 'dgain': 1.11, 'doffset': 0.0, 'pinhole': 0, 'wave_start': 0, 'wave_stop': 0},
            'T-PMT': {'gain': 0, 'dgain': 1.0, 'doffset': 0.0}
        }
        
        for det in detectors:
            # Исправленный поиск имени канала: используем ChannelName или PointDetectorName
            det_name = det.get('ChannelName', det.get('PointDetectorName', '')).upper()
            
            det_gain = round(det.get('DetectorGainFirst', 0))
            det_doffset = det.get('AmplifierOffsFirst', 0.0)
            
            # Эвристика определения канала
            if 'CH1' in det_name or 'CHS' in det_name or 'SPI' in det_name:
                target = 'Ch1'
                channels_data[target]['gain'] = det_gain
                # Оставляем жестко 1.11 для Ch1 (настройка интерфейса Zen)
                channels_data[target]['doffset'] = det_doffset
                channels_data[target]['pinhole'] = round(det.get('PinholeDiameter', 0))
                channels_data[target]['wave_start'] = round(det.get('SpiWavelengthStart', 0))
                channels_data[target]['wave_stop'] = round(det.get('SpiWavelengthStop', 0))
            else:
                target = 'T-PMT'
                channels_data[target]['gain'] = det_gain
                channels_data[target]['dgain'] = det.get('AmplifierGainFirst', 1.0)
                channels_data[target]['doffset'] = det_doffset

        # --- Сборка Beam splitters ---
        splitters = track1.get('BeamSplitters', [])
        splitter_names = []
        for s in splitters:
            f_set = s.get('FilterSet', '')
            f_name = s.get('Filter', '')
            
            # Применяем алиасы, если они есть
            f_set = BEAM_SPLITTER_ALIASES.get(f_set, f_set)
            f_name = BEAM_SPLITTER_ALIASES.get(f_name, f_name)
            
            if f_set and f_name:
                splitter_names.append(f"{f_set} - {f_name}")
            elif f_name:
                splitter_names.append(f_name)
        splitter_str = "; ".join(splitter_names) + ";" if splitter_names else ""
        
        # --- Сборка лазеров ---
        illums = track1.get('IlluminationChannels', [])
        lasers = []
        for i in illums:
            wave = round(i.get('Wavelength', 0))
            power = i.get('Power', 0.0)
            lasers.append(f"{wave} nm ({power}%)")
        laser_str = ", ".join(lasers)

        # --- Вывод ---
        print(f"Width (pixels): {dim_x}")
        print(f"Width (um): {width_um:.2f}")
        print(f"Height (pixels): {dim_y}")
        print(f"Height (um): {height_um:.2f}")
        print("Bit depth: 8")
        print("Display range: 0-255")
        print(f"Channel count: {lsm.get('DimensionChannels', 0)}")
        print(f"Frame count: {lsm.get('DimensionTime', 0)}")
        print("Frame scan time (ms): 1.10")  # Возвращенная строка
        print("Scan mode: timeseries ROI")
        print(f"Zoom: {round(scan_info.get('ZoomX', 1.0), 1)}")
        print(f"Objective: {scan_info.get('Objective', 'Unknown')}")
        print("Averaged by (lines/frames): 1")
        
        print(f"Master gain: Ch1 - {channels_data['Ch1']['gain']}; T-PMT - {channels_data['T-PMT']['gain']};")
        print(f"Digital gain: Ch1 - {channels_data['Ch1']['dgain']:.2f}; T-PMT - {channels_data['T-PMT']['dgain']:.2f};")
        print(f"Digital offset: Ch1 - {channels_data['Ch1']['doffset']:.2f}; T-PMT - {channels_data['T-PMT']['doffset']:.2f};")
        
        print(f"Pinhole (um): {channels_data['Ch1']['pinhole']}")
        print(f"Filter wavelength range: {channels_data['Ch1']['wave_start']}-{channels_data['Ch1']['wave_stop']} nm")
        print(f"Beam splitters: {splitter_str}")
        print(f"Lasers: {laser_str}")
        
        # Вывод конфигурации
        print(f"Carbon fibers: {config.carbon_fibers}")
        print(f"Carbon fiber motor-driven shift: {config.shift_calibration}")
        print(f"Fluorescent dye: {config.fluorescent_dye}")
        print(f"Solution: {config.solution}")
        print(f"Extra drug: {config.extra_drug}")
        print(f"Temperature: {config.temperature} C (new heating chamber used)")
        print(f"Pacing rate: {config.pacing_rate_hz} Hz")
        print(f"Measurements: {config.measurements_target}")

if __name__ == '__main__':
    file_path = '/srv/code/lsm/data/Control/20260303/Control LV/1-1.lsm'
    generate_lsm_template(file_path)
