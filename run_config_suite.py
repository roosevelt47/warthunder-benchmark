"""
War Thunder Benchmark Suite Runner

Usage:
    python run_config_suite.py              # Normal mode (launches game)
    python run_config_suite.py --no-launch  # Skip game launch
"""

import tempfile
import subprocess
import numpy as np
import cv2
import pytesseract
import pyautogui
import yaml
import os
import sys
import time
import csv
from datetime import datetime
import shutil


class BenchmarkSuite:
    def __init__(self, config_file="benchmark_config.yaml", skip_launch=False):
        """Initialize benchmark suite from YAML config"""
        self.config_file = config_file
        self.config = self.load_config()
        self.skip_launch = skip_launch

        self.app_id = "236390"
        self.configs_folder = "configs"
        self.templates_folder = "templates"

        self.game_config_path = self._find_game_config()
        if not self.game_config_path:
            print("[!] Could not find War Thunder config.blk")
            print("    Please edit run_config_suite.py and set the path manually")
            sys.exit(1)

        self.confidence = 0.8
        self.click_delay = 0.5
        self.animation_duration = 0.1

        self.results_file = self.config.get(
            'results_file', 'benchmark_results.csv')
        self.results = []

        pyautogui.PAUSE = 1
        pyautogui.FAILSAFE = True
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

        self.ahk_executable = r"C:\Program Files\AutoHotkey\v2\AutoHotkey64.exe"
        self._check_ahk_installed()

    def _find_game_config(self):
        """Find War Thunder config.blk file location"""
        possible_paths = [
            r"C:\Program Files (x86)\Steam\steamapps\common\War Thunder\config.blk",
            r"C:\Program Files\Steam\steamapps\common\War Thunder\config.blk",
            r"D:\SteamLibrary\steamapps\common\War Thunder\config.blk",
            r"D:\Steam\steamapps\common\War Thunder\config.blk",
            r"E:\SteamLibrary\steamapps\common\War Thunder\config.blk",
            r"C:\Games\War Thunder\config.blk",
            r"D:\Games\War Thunder\config.blk",
        ]

        for path in possible_paths:
            if os.path.exists(path):
                print(f"[OK] Found game config at: {path}")
                return path

        print("[!] Could not auto-detect War Thunder installation")
        print("    Searching common Steam library folders...")

        import winreg
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                 r"Software\Valve\Steam")
            steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
            winreg.CloseKey(key)

            config_path = os.path.join(
                steam_path, "steamapps", "common", "War Thunder", "config.blk")
            if os.path.exists(config_path):
                print(f"✅ Found game config at: {config_path}")
                return config_path

            vdf_path = os.path.join(
                steam_path, "steamapps", "libraryfolders.vdf")
            if os.path.exists(vdf_path):
                with open(vdf_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    import re
                    paths = re.findall(r'"path"\s+"([^"]+)"', content)
                    for lib_path in paths:
                        config_path = os.path.join(lib_path.replace(
                            '\\\\', '\\'), "steamapps", "common", "War Thunder", "config.blk")
                        if os.path.exists(config_path):
                            print(f"[OK] Found game config at: {config_path}")
                            return config_path
        except:
            pass

        print("[!] Could not find War Thunder config.blk")
        print("    Please enter the path manually:")
        user_path = input("   Path to config.blk: ").strip().strip('"')
        if os.path.exists(user_path):
            print(f"[OK] Using: {user_path}")
            return user_path

        return None

    def _check_ahk_installed(self):
        """Check if AutoHotkey v2 is installed"""
        possible_paths = [
            r"C:\Program Files\AutoHotkey\v2\AutoHotkey64.exe",
            r"C:\Program Files\AutoHotkey\v2\AutoHotkey32.exe",
        ]

        for path in possible_paths:
            if os.path.exists(path):
                self.ahk_executable = path
                print(f"[OK] Found AutoHotkey v2 at: {path}")
                return True

        print("[!] AutoHotkey v2 not found - clicks may not work properly")
        return False

    def load_config(self):
        """Load YAML configuration"""
        if not os.path.exists(self.config_file):
            print(f"[!] Config file not found: {self.config_file}")
            sys.exit(1)

        with open(self.config_file, 'r') as f:
            return yaml.safe_load(f)

    def backup_game_config(self):
        """Backup current game config"""
        if not os.path.exists(self.game_config_path):
            print("[!] Game config not found, cannot backup")
            return False

        backup_path = self.game_config_path + ".backup"
        shutil.copy2(self.game_config_path, backup_path)
        print(f"[OK] Backed up config to: {backup_path}")
        return True

    def apply_config(self, config_name):
        """Apply a graphics config from configs folder"""
        preset_file = None
        for ext in ['.txt', '.blk']:
            test_path = os.path.join(self.configs_folder, config_name + ext)
            if os.path.exists(test_path):
                preset_file = test_path
                break

        if not preset_file:
            print(
                f"[!] Config '{config_name}' not found in {self.configs_folder}/")
            return False

        try:
            shutil.copy2(preset_file, self.game_config_path)
            print(f"[OK] Applied config: {config_name}")
            return True
        except Exception as e:
            print(f"[!] Error applying config: {e}")
            return False

    def ahk_activate_window(self, window_title="War Thunder"):
        """Activate game window using AutoHotkey v2"""
        ahk_script = f"""
WinActivate("{window_title}")
Sleep(300)
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ahk', delete=False) as f:
            f.write(ahk_script)
            script_path = f.name

        try:
            subprocess.run([self.ahk_executable, script_path], timeout=5)
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"[!] Window activation failed: {e}")
            return False
        finally:
            try:
                os.unlink(script_path)
            except:
                pass

    def ahk_click(self, x, y):
        """Click at coordinates using AutoHotkey v2"""
        ahk_script = f"""
CoordMode("Mouse", "Screen")
MouseMove({x}, {y}, 0)
Sleep(100)
Click()
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.ahk', delete=False) as f:
            f.write(ahk_script)
            script_path = f.name

        try:
            subprocess.run([self.ahk_executable, script_path], timeout=5)
            time.sleep(0.3)
            return True
        except:
            return False
        finally:
            try:
                os.unlink(script_path)
            except:
                pass

    def find_and_click(self, template_name, description, timeout=10, confidence=None):
        """Find and click a UI element"""
        template_path = os.path.join(self.templates_folder, template_name)

        if not os.path.exists(template_path):
            print(f"[!] Template not found: {template_path}")
            return False

        search_confidence = confidence if confidence is not None else self.confidence
        print(
            f"[*] Looking for {description}... (confidence: {search_confidence})")

        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                location = pyautogui.locateCenterOnScreen(
                    template_path, confidence=search_confidence)

                if location:
                    print(f"[OK] Found {description} at {location}")

                    self.ahk_activate_window("War Thunder")

                    if self.animation_duration > 0:
                        pyautogui.moveTo(location.x, location.y,
                                         duration=self.animation_duration)

                    self.ahk_click(location.x, location.y)
                    time.sleep(self.click_delay)
                    return True

            except pyautogui.ImageNotFoundException:
                pass
            except Exception as e:
                print(f"[!] Error: {e}")

            time.sleep(0.5)

        print(f"[!] Could not find {description} after {timeout} seconds")
        return False

    def wait_for_image(self, template_name, description, timeout=300):
        """Wait for an image to appear"""
        template_path = os.path.join(self.templates_folder, template_name)

        if not os.path.exists(template_path):
            print(f"[*] Template not found, waiting {timeout}s...")
            time.sleep(timeout)
            return True

        print(f"[*] Waiting for {description}...")
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                location = pyautogui.locateOnScreen(
                    template_path, confidence=self.confidence)
                if location:
                    print(f"[OK] Found {description}!")
                    time.sleep(2)
                    return True
            except:
                pass
            time.sleep(1)

        print(f"[!] Timeout after {timeout} seconds")
        return False

    def capture_and_parse_results(self, benchmark_name, config_name):
        """Capture screenshot and extract FPS values"""
        print("[*] Capturing results...")

        os.makedirs("screenshots", exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        screenshot_path = f'screenshots/benchmark_{config_name}_{timestamp}.png'
        screenshot = pyautogui.screenshot()
        screenshot.save(screenshot_path)
        print(f"[OK] Screenshot saved: {screenshot_path}")

        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        height, width = img.shape[:2]
        x = width // 4
        y = height // 3
        w = width // 2
        h = height // 3
        result_img = img[y:y+h, x:x+w]

        gray = cv2.cvtColor(result_img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

        try:
            text = pytesseract.image_to_string(thresh)
            print("\n[*] OCR Results:")
            print(text)

            import re
            avg_fps, min_fps, rating = None, None, None

            for line in text.split('\n'):
                line_lower = line.lower()
                numbers = re.findall(r'\d+\.?\d*', line)

                if 'average' in line_lower and 'fps' in line_lower and numbers:
                    avg_fps = float(numbers[0])
                    print(f"    Parsed Average FPS: {avg_fps}")
                elif ('minimal' in line_lower or 'minimum' in line_lower) and 'fps' in line_lower and numbers:
                    min_fps = float(numbers[0])
                    print(f"    Parsed Minimum FPS: {min_fps}")
                elif 'rating' in line_lower and numbers:
                    rating = float(numbers[0])
                    print(f"    Parsed Rating: {rating}")

            return {
                'timestamp': timestamp,
                'benchmark_name': benchmark_name,
                'config': config_name,
                'average_fps': avg_fps,
                'minimal_fps': min_fps,
                'rating': rating,
                'screenshot': screenshot_path
            }
        except Exception as e:
            print(f"[!] OCR failed: {e}")
            return {
                'timestamp': timestamp,
                'benchmark_name': benchmark_name,
                'config': config_name,
                'average_fps': None,
                'minimal_fps': None,
                'rating': None,
                'screenshot': screenshot_path
            }

    def save_result(self, result):
        """Save a single result to CSV immediately"""
        file_exists = os.path.exists(self.results_file)

        with open(self.results_file, 'a', newline='', encoding='utf-8') as f:
            fieldnames = ['timestamp', 'benchmark_name', 'config',
                          'average_fps', 'minimal_fps', 'rating', 'screenshot']
            writer = csv.DictWriter(f, fieldnames=fieldnames)

            if not file_exists:
                writer.writeheader()

            writer.writerow(result)

        print(f"[OK] Result saved to: {self.results_file}")

    def run_single_benchmark(self, benchmark_config):
        """Run a single benchmark with specified config"""
        name = benchmark_config['name']
        config = benchmark_config['config']
        bench_type = benchmark_config['type']

        print("\n" + "="*70)
        print(f"[*] RUNNING: {name}")
        print(f"    Config: {config} | Type: {bench_type}")
        print("="*70)


        if not self.apply_config(config):
            return False

        if self.skip_launch:
            print("\n[*] Skipping game launch (assuming already open)")
            print("[!] Make sure game is on HOME SCREEN")
            print("[i] Config has been applied - changes take effect immediately in-game")
            time.sleep(2)
        else:
            print("\n" + "="*70)
            print("[*] LAUNCHING WAR THUNDER VIA STEAM")
            print("="*70)
            print(f"Steam App ID: {self.app_id}")
            print("Command: steam://rungameid/236390")
            os.startfile(f"steam://rungameid/{self.app_id}")
            print("[OK] Launch command sent to Steam")
            print("[*] Waiting for game to load (60 seconds)...")
            time.sleep(60)
            print("[OK] Wait complete - starting automation")
            print("="*70)

        if not self.find_and_click('battles_button.png', 'Battles button'):
            return False

        if not self.find_and_click('benchmarks_menu.png', 'Benchmarks menu'):
            return False

        template = f'{bench_type}_benchmark.png'
        if not self.find_and_click(template, f'{bench_type} benchmark'):
            return False

        print("\n[*] Clicking Start button")
        print("    Using lower confidence (0.6) for red button")
        if not self.find_and_click('start_button.png', 'Start button', confidence=0.6):
            return False

        print("[OK] Benchmark started!")

        print("\n[*] Waiting for benchmark to complete (typically 2-3 minutes)...")
        self.wait_for_image('results_screen.png',
                            'results screen', timeout=240)

        result = self.capture_and_parse_results(name, config)

        self.save_result(result)

        print("\n" + "="*50)
        print(f"RESULTS - {name}")
        print("="*50)
        print(f"Average FPS: {result['average_fps']}")
        print(f"Minimal FPS: {result['minimal_fps']}")
        print(f"Rating: {result['rating']}")
        print("="*50)

        if self.find_and_click('Okay_end_results.png', 'OK button', timeout=5, confidence=0.7):
            print("[OK] Results dismissed")
            time.sleep(2)

        return True

    def run_suite(self):
        """Run all benchmarks defined in config"""
        benchmarks = self.config.get('benchmarks', [])
        settings = self.config.get('settings', {})

        if not benchmarks:
            print("[!] No benchmarks defined in config file")
            return

        if not os.path.exists(self.configs_folder):
            print(f"[!] Configs folder not found: {self.configs_folder}/")
            print(
                "    Create it and add your graphics config files (e.g., high.txt, low.txt)")
            return

        missing_configs = []
        for benchmark in benchmarks:
            config_name = benchmark.get('config')
            if config_name:
                found = False
                for ext in ['.txt', '.blk']:
                    if os.path.exists(os.path.join(self.configs_folder, config_name + ext)):
                        found = True
                        break
                if not found:
                    missing_configs.append(config_name)

        if missing_configs:
            print(f"[!] Missing config files in {self.configs_folder}/:")
            for cfg in missing_configs:
                print(f"    - {cfg}.txt or {cfg}.blk")
            return

        print("\n" + "="*70)
        print("[*] BENCHMARK SUITE")
        print("="*70)
        print(f"Total benchmarks: {len(benchmarks)}")
        print(f"Results file: {self.results_file}")
        print(f"Game config: {self.game_config_path}")
        print(f"Graphics configs: {self.configs_folder}/")
        print(
            f"Delay between runs: {settings.get('delay_between_runs', 10)}s")
        print("="*70)

        if settings.get('backup_original_config', True):
            self.backup_game_config()

        input("\n[*] Press ENTER to start benchmark suite... ")

        successful = 0
        failed = 0

        for i, benchmark in enumerate(benchmarks, 1):
            print(f"\n\n{'='*70}")
            print(f"[*] BENCHMARK {i} of {len(benchmarks)}")
            print(f"{'='*70}")

            try:
                success = self.run_single_benchmark(benchmark)

                if success:
                    successful += 1
                else:
                    failed += 1
                    response = input(
                        "\n[?] Continue with remaining benchmarks? (y/n): ")
                    if response.lower() != 'y':
                        break

                if i < len(benchmarks):
                    delay = settings.get('delay_between_runs', 10)
                    print(
                        f"\n[*] Waiting {delay} seconds before next benchmark...")
                    time.sleep(delay)

            except KeyboardInterrupt:
                print("\n\n[!] Aborted by user")
                break
            except Exception as e:
                print(f"\n[!] Error: {e}")
                failed += 1
                response = input(
                    "\n[?] Continue with remaining benchmarks? (y/n): ")
                if response.lower() != 'y':
                    break

        print("\n" + "="*70)
        print("[*] BENCHMARK SUITE COMPLETE")
        print("="*70)
        print(f"[OK] Successful: {successful}")
        print(f"[!] Failed: {failed}")
        print(f"Results saved in: {self.results_file}")
        print(f"Screenshots in: screenshots/")
        print("="*70)


if __name__ == "__main__":
    try:
        skip_launch = "--no-launch" in sys.argv or "-n" in sys.argv

        if skip_launch:
            print("[i] Running in NO-LAUNCH mode (game must already be open)")

        suite = BenchmarkSuite("benchmark_config.yaml",
                               skip_launch=skip_launch)
        suite.run_suite()
    except KeyboardInterrupt:
        print("\n\n[!] Aborted by user")
    except Exception as e:
        print(f"\n\n[!] Error: {e}")
        import traceback
        traceback.print_exc()
