# Can an offshore wind plant make hydrogen and its own water?

**Rajat Kumar**, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg

**Portfolio and contact:** [Energy modelling projects](https://github.com/errajat060/energy-modelling-projects) · [Website](https://errajat060.github.io/energy-modelling-projects/) · [LinkedIn](https://www.linkedin.com/in/rajat-k-914028201/) · [ResearchGate](https://www.researchgate.net/profile/Rajat-Kumar-88) · [ORCID](https://orcid.org/0009-0009-8115-8099)

<a href="https://errajat060.github.io/energy-modelling-projects/#watch-offshore-wind-hydrogen-water"><img src="https://errajat060.github.io/energy-modelling-projects/scenes/offshore-wind-hydrogen-water.svg" width="560" alt="Moving drawing. Wind gives power at sea. A small unit turns seawater into pure water. It needs about 0.1 % of the electrolyzer's power. Power and water become hydrogen, 320 kg in four example hours."></a>

**[Watch how it works in three steps](https://errajat060.github.io/energy-modelling-projects/#watch-offshore-wind-hydrogen-water)** · [Interactive hub with all projects and case studies](https://errajat060.github.io/energy-modelling-projects/hub/)

**Read this study on one page:** [English](https://errajat060.github.io/offshore-wind-hydrogen-water/) · [Deutsch](https://errajat060.github.io/offshore-wind-hydrogen-water/de/) · [Italiano](https://errajat060.github.io/offshore-wind-hydrogen-water/it/). The page can also read itself aloud.

**A new small model on this topic:** [What can hydrogen do with wind power that the cable cannot carry?](https://errajat060.github.io/energy-modelling-projects/hub/#study-wind) A first estimate with sliders, code and limits.

[![Tests](https://github.com/errajat060/offshore-wind-hydrogen-water/actions/workflows/tests.yml/badge.svg)](https://github.com/errajat060/offshore-wind-hydrogen-water/actions/workflows/tests.yml)
[![Animated page](https://img.shields.io/badge/open-animated%20page-d9730d)](https://errajat060.github.io/offshore-wind-hydrogen-water/)
[![Paper: PDF](https://img.shields.io/badge/paper-PDF-b31b1b)](paper/paper.pdf)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--8115--8099-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-8115-8099)
[![Portfolio](https://errajat060.github.io/energy-modelling-projects/badge.svg)](https://errajat060.github.io/energy-modelling-projects/)

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](model.py)
[![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)](requirements.txt)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy&logoColor=white)](requirements.txt)
[![Solver: HiGHS](https://img.shields.io/badge/solver-HiGHS-2e7d32)](https://highs.dev)
[![MATLAB interface](https://img.shields.io/badge/MATLAB%20interface-e16737)](matlab)

How much hydrogen can a small offshore plant produce when desalination and electrolysis must share variable wind power? This independent educational linear program schedules electrolysis, desalination, water storage and wind curtailment.

**All inputs are invented for illustration, not measurements.** This is not a reproduction or validation of a published study, a real offshore plant, or a design recommendation. There are no costs or revenue in the objective; output is not an estimate of profit.

![Animated chart: wind power, electrolyzer power, water made and water stored in four hours](figures/animation.gif)

*`python animate.py` draws this figure from the model. It needs Matplotlib.*

**Skills shown here:** linear programming with SciPy and HiGHS, scheduling with water storage and wind curtailment, calling a Python model from MATLAB, automated tests.

## New to the topic? Start here

An electrolyzer at sea needs power and pure water, and making pure water from seawater also takes power. This model shares the wind power between both and uses a small tank to store water for later.

**Guess first:** Which needs more of the wind power here: the electrolyzer or the desalination?

<details>
<summary>Show the answer</summary>

The electrolyzer, by far. In the first hour of the example it takes 3.996 of the 4 MW. Desalination needs very little power, but without its water there is no hydrogen.

</details>

## Results

| Hour | Wind, MW | Electrolyzer, MW | Desalination, m³/h | Water in the tank at the end, m³ | Unused wind, MW |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 3.996 | 0.799 | 0 | 0 |
| 2 | 8 | 5.000 | 1.400 | 0.4 | 2.993 |
| 3 | 2 | 2.000 | 0 | 0 | 0 |
| 4 | 6 | 5.000 | 1.000 | 0 | 0.995 |

The plant makes 319.9 kg of hydrogen. In the windy second hour it stores water, so in the weak third hour all the wind power can go to the electrolyzer.

These numbers come from the example in this repository, not from a real plant.

The [short paper](paper/paper.pdf) (PDF, two pages and code) explains the method, the results and the limits. It is not peer reviewed.

## Run it

Requires Python 3.10+ and SciPy/NumPy. In an Anaconda environment or a Python virtual environment:

```bash
python -m pip install -r requirements.txt
python example.py
python -m unittest discover -s tests -v
```

The optimization uses SciPy's `linprog(method="highs")`, appropriate for this continuous linear program. Edit `example.py` to explore a different synthetic scenario. The model accepts a `Scenario` and returns a total plus period-by-period values; `tests/test_model.py` includes a storage comparison.

### MATLAB interface

The files in `matlab/` call the **same Python/SciPy HiGHS model** through MATLAB's Python interface. This is an integration example, not an independent MATLAB implementation or an independent solver validation. It requires a MATLAB-compatible Python environment with this project's dependencies installed. Select that environment with `pyenv` before Python is loaded if MATLAB does not choose it automatically. All nine fields in `matlab/run_example.m`, including initial inventory, are required by the MATLAB wrapper; Python checks the inputs.

From the project root:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  /Applications/MATLAB_R2026b.app/bin/matlab -singleCompThread -batch "addpath('matlab'); test_integration"
```

The check runs the same four-period example, verifies its analytic bound, balances, capacities and invalid-input handling, and checks a separate water-storage case. MATLAB R2026b was available, but its Optimization Toolbox was not installed; no MATLAB optimizer was used. MATLAB commercial-use rights have not been verified and depend on the user's own license.

## Model and units

Each period has a wind supply in MW and a duration in hours. Electrolyzer load and curtailment are MW; desalination is m³/hour. At every step:

```text
wind MW = electrolyzer MW + desalination m³/h × electricity kWh/m³ / 1000 + curtailment MW
hydrogen kg = electrolyzer MW × duration h × hydrogen yield kg/MWh
end water m³ = start water m³ + desalination m³/h × duration h − hydrogen kg × water m³/kg
```

Maximize total hydrogen across the horizon subject to electrolyzer, desalination and water-tank capacities and nonnegative flows. The final tank inventory must equal the initial inventory, so there is no net consumption of initial water; initial inventory may still be used earlier and replenished later. No grid import or water discharge is modeled. Power and flow are constant within each period. The LP can have multiple equally optimal schedules; the reported schedule is one optimum, not necessarily the only one. The implementation uses dense matrices and is intended for small educational cases, not long time series.

The synthetic four one-hour periods use wind of 4, 8, 2 and 6 MW, a 5 MW electrolyzer, a yield of 20 kg/MWh, water consumption of 0.01 m³/kg, desalination capacity of 1.5 m³/h at 5 kWh/m³ and a 1 m³ tank initially empty. These inputs are assumptions, not taken from the source. They are intentionally simple and are not calibrated.

For these inputs, the example yields approximately **319.92 kg of hydrogen** across four hours. This is a solver result for the synthetic scenario, not a measured or validated performance estimate.

The model omits startup, minimum load, ramps, conversion efficiency variation, seawater intake, brine disposal, water losses, treatment beyond the aggregate coefficient, degradation, offshore transmission, hydrogen compression/storage, reliability, environmental impacts and costs. Thus it cannot establish engineering feasibility or economic viability.

## Where the question comes from

**Topic source:** Alejandro Aranda Marquez, *Requirements Evaluation for the Implementation of Offshore Electrolysers in Green Hydrogen Production: An Approach for the Marine Industry*, Université de Liège and Universidad Politécnica de Madrid, 2025. [Institutional record](https://matheo.uliege.be/handle/2268.2/25049). Thanks to the author and institutions for their contribution.

The institutional record was consulted for attribution and broad subject matter only; no source text, code, figures, data, model or results are reproduced. The equations, example values and code here are independently formulated. My [pipeline-versus-onsite project](https://github.com/errajat060/hydrogen-pipeline-vs-onsite-germany) informed the approachable project presentation, not the numerical results or code. Project contributor: [Rajat Kumar](https://orcid.org/0009-0009-8115-8099).

### Software acknowledgments

<details>
<summary>Show the software and versions</summary>

The model and tests were run with the following tools:

| Software | Role | Verified version |
|---|---|---|
| [Python](https://www.python.org/) | Programming language and standard-library `unittest` runner; Anaconda-packaged distribution | 3.14.6 |
| [NumPy](https://numpy.org/) | Numerical arrays and LP matrices | 2.4.6 |
| [SciPy](https://scipy.org/) | `linprog` optimization interface | 1.18.0 |
| [HiGHS](https://highs.dev/) | Linear-programming solver called through SciPy | Bundled version not verified |
| [MATLAB](https://www.mathworks.com/products/matlab.html) | Interface and integration checks calling the Python model, not an independent optimizer | R2026b (26.2.0.3386108) |
| GNU Bash | Shell for running checks | 3.2.57 |
| [curl](https://curl.se/) | Checked the institutional reference metadata | 8.21.0 |
| [GitHub Copilot](https://github.com/features/copilot) | AI assistance in drafting the code and documentation | Not recorded |

These are acknowledgments of tools, not claims that their maintainers contributed to this project. Third-party software remains subject to its own licenses.

</details>

## Limits

- All inputs are made up, and only four hours are modelled.
- No costs, start-up, minimum load, brine disposal or hydrogen storage.
- The MATLAB files call the Python model, so they are not an independent check.

## The other small models in this series

- [Why does a hydrogen vessel get hot when it is filled?](https://github.com/errajat060/compressed-hydrogen-bunkering)
- [How much electricity does iron from hydrogen need?](https://github.com/errajat060/hydrogen-dri-steel-balance)
- [How big must a solar and hydrogen island grid be?](https://github.com/errajat060/solar-hydrogen-microgrid-sizing)
- [Can the waste heat of an electrolyzer warm homes?](https://github.com/errajat060/electrolyzer-waste-heat-district-energy)

<!-- related -->
## Related projects

- [How much wind power reaches a steady user in the same hour, and does a battery pay off?](https://github.com/errajat060/battery-for-steady-wind-power)
- [What can a factory do with surplus wind power?](https://github.com/errajat060/offshore-wind-surplus-steam)
- [Where should electrolyzers stand if a power line is full?](https://github.com/errajat060/electrolyzers-power-grid-congestion)
- [How much wind does green hydrogen need, matched by the month or by the hour?](https://github.com/errajat060/green-hydrogen-hourly-matching)
- [One large electrolyzer or many small blocks on wind power?](https://github.com/errajat060/electrolyzer-blocks-wind-following)
- [How does a PEM electrolyzer behave, from the cell to the plant?](https://github.com/errajat060/pem-electrolyzer-model)
- [How much power does an alkaline plant need at part load?](https://github.com/errajat060/alkaline-electrolysis-plant-balance)
- [All my projects](https://github.com/errajat060/energy-modelling-projects)
<!-- /related -->

## Questions and thanks

- **A question or a mistake?** [Open an issue](https://github.com/errajat060/offshore-wind-hydrogen-water/issues/new) or [write to me from my website](https://errajat060.github.io/energy-modelling-projects/#write).
- **Was it useful?** A star helps other people find it. If you use a number, a figure or code, please cite it: GitHub shows "Cite this repository" on the right.

## Licence

Original project code is available under the [MIT License](LICENSE), copyright Rajat Kumar. This does not grant rights to the referenced source or third-party dependencies, which retain their own terms.
