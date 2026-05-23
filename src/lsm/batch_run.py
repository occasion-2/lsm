import argparse
from pathlib import Path
from contextlib import redirect_stdout

try:
    from .lsm_extractor import generate_lsm_template, ExperimentConfig
except ImportError:
    from lsm_extractor import generate_lsm_template, ExperimentConfig

def process_directory(directory_path: str, config: ExperimentConfig):
    folder = Path(directory_path)
    
    # Search for ALL .lsm files in the specified folder and its subfolders
    lsm_files = list(folder.rglob("*.lsm"))
    
    if not lsm_files:
        print(f"Файлы .lsm не найдены в директории: {folder}")
        return

    print(f"Найдено .lsm файлов: {len(lsm_files)}")
    print("-" * 40)

    success_count = 0

    for file_path in lsm_files:
        # Create a name for the text file (e.g. 1-1.txt instead of 1-1.lsm)
        txt_output_path = file_path.with_suffix(".txt")
        
        print(f"Обработка: {file_path.name} -> {txt_output_path.name}")
        
        try:
            # Open the text file for writing
            with open(txt_output_path, "w", encoding="utf-8") as out_file:
                # Redirect all print() output from generate_lsm_template to this file
                with redirect_stdout(out_file):
                    generate_lsm_template(str(file_path), config)
            success_count += 1
        except Exception as e:
            print(f"Ошибка при обработке {file_path.name}: {e}")

    print("-" * 40)
    print(f"Готово! Успешно создано блокнотов: {success_count} из {len(lsm_files)}")

def main():
    # Setup command line arguments
    parser = argparse.ArgumentParser(description="Пакетный запуск LSM экстрактора")
    parser.add_argument("folder", help="Путь к папке с .lsm файлами (включая подпапки)")
    parser.add_argument("--pacing", type=float, default=1.0, help="Частота стимуляции (Hz)")
    parser.add_argument("--temp", type=float, default=36.0, help="Температура (C)")
    parser.add_argument("--dye", type=str, default="Fluo-8", help="Флуоресцентный краситель")
    parser.add_argument("--drug", type=str, default="no (control solution)", help="Extra drug (препарат)")
    parser.add_argument("--target", type=str, default="LV", help="Measurements (область измерения)")
    parser.add_argument("--sol", type=str, default="NormalTyrode (140 mM NaCl, 5.4 mM KCl, 1.8 mM CaCl2 dihydrate)", help="Solution (раствор)")
    parser.add_argument("--fibers", type=str, default="no", help="Carbon fibers (углеродные волокна)")
    parser.add_argument("--shift", type=str, default="without calibrated (10 units per stretch)", help="Shift calibration (калибровка сдвига)")
    
    args = parser.parse_args()

    # Create config for the current experiment (folder)
    current_experiment_config = ExperimentConfig(
        pacing_rate_hz=args.pacing,
        temperature=args.temp,
        fluorescent_dye=args.dye,
        extra_drug=args.drug,
        measurements_target=args.target,
        solution=args.sol,
        carbon_fibers=args.fibers,
        shift_calibration=args.shift
    )

    print(f"Параметры эксперимента:")
    print(f"  Pacing rate: {current_experiment_config.pacing_rate_hz} Hz")
    print(f"  Temperature: {current_experiment_config.temperature} C")
    print(f"  Fluorescent dye: {current_experiment_config.fluorescent_dye}")
    print(f"  Extra drug: {current_experiment_config.extra_drug}")
    print(f"  Measurements: {current_experiment_config.measurements_target}")
    print(f"  Solution: {current_experiment_config.solution}")
    print(f"  Carbon fibers: {current_experiment_config.carbon_fibers}")
    print("-" * 40)

    process_directory(args.folder, current_experiment_config)

if __name__ == '__main__':
    main()
