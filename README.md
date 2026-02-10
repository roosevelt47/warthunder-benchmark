# War Thunder Benchmark Automation

Automated benchmark runner for War Thunder. Supports multiple graphics configs and saves results to CSV.

## Requirements

**Software:**
- Python 3.8+
- AutoHotkey v2: https://www.autohotkey.com/
- Tesseract OCR: Install to `C:\Program Files\Tesseract-OCR\`
- War Thunder (Steam version)

**Python packages:**
```bash
pip install -r req.txt
```

## Core Files

**Required scripts:**
- `run_config_suite.py` - Main suite runner
- `benchmark_config.yaml` - Configuration file
- `check_templates.py` - Verify template setup
- `test_screenshot.py` - Test individual templates
- `req.txt` - Python dependencies

**Required templates (in `templates/` folder):**
- `battles_button.png`
- `benchmarks_menu.png`
- `start_button.png`
- `Okay_end_results.png`
- `{benchmark_type}_benchmark.png` (e.g., `tank_benchmark.png`)

**Required configs (in `configs/` folder):**
- Graphics config files: `high.txt`, `low.txt`, etc. (War Thunder config.blk format)

## Setup

1. Install dependencies:
```bash
pip install -r req.txt
```

2. Install AutoHotkey v2 from https://www.autohotkey.com/

3. Capture UI templates:
   - Open War Thunder to relevant screens
   - Use Windows Snipping Tool (Win+Shift+S)
   - Save as PNG to `templates/` folder
   - Crop tightly around UI elements

4. Add graphics configs to `configs/` folder

5. Verify setup:
```bash
python check_templates.py
```

## Usage

Edit configuration:
```bash
notepad benchmark_config.yaml
```

Example config:
```yaml
results_file: "benchmark_results.csv"

benchmarks:
  - name: "High Settings - Tank"
    config: "high"
    type: "tank"

settings:
  delay_between_runs: 10
  backup_original_config: true
```

Run benchmarks:
```bash
# Full automation (launches game)
python run_config_suite.py

# Skip game launch (game already open)
python run_config_suite.py --no-launch
```

Test templates:
```bash
python test_screenshot.py battles_button.png
```

## Output

Results saved to CSV (default: benchmark_results.csv):
```csv
timestamp,benchmark_name,config,average_fps,minimal_fps,rating,screenshot
20260209_143022,High - Tank,high,89.5,42.1,8576.2,screenshots/benchmark_high_20260209_143022.png
```

Results written after each benchmark completes (safe to abort mid-run).

## Commands

```bash
# Verify templates
python check_templates.py

# Test template detection
python test_screenshot.py template_name.png

# Run suite
python run_config_suite.py

# Run suite (skip game launch)
python run_config_suite.py --no-launch

# View results
notepad benchmark_results.csv
```

## Troubleshooting

Clicks not registering:
- Ensure AutoHotkey v2 installed
- Use borderless windowed mode (not fullscreen)
- Verify game window is active

Template not found:
- Check file exists: dir templates\{name}.png
- Test: python test_screenshot.py {name}.png
- Recapture if game UI changed

Config not found:
- Check file exists: dir configs\{name}.txt
- Config name in YAML must match filename (no extension)

Wrong game path:
- Script auto-detects War Thunder installation
- If fails, prompts for manual entry

Results not saving:
- Check disk space and write permissions
- File created automatically if doesn't exist

## Repository Files

Must include:
- run_config_suite.py
- benchmark_config.yaml
- check_templates.py
- test_screenshot.py
- req.txt
- README.md

User must create (not in repo):
- templates/ - Captured from their game
- configs/ - Their graphics settings
- screenshots/ - Generated output
- benchmark_results.csv - Generated output
