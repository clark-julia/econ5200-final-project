# Philadelphia Sweetened Beverage Tax

ECON 5200 final project

Dashboard: (https://econ5200-final-project-imgyg3i9bdsw9asukejloj.streamlit.app/)

## Question

Philadelphia put a tax of 1.5 cents per ounce on sweetened beverages in January 2017. Did it reduce how much of these beverages people buy, and by how much? The city would want to see at least a 10% fall to say it's working.

## Result

The tax changes taxed-beverage volume in the Philadelphia metro by about -5.4% (95% CI -14.1% to +4.2%). That is under the 10% fall and the interval includes zero, so I can't say the tax works or that it doesn't.

## What I did

Difference-in-differences using USDA F-MAP data, comparing Philadelphia to 8 other metros before and after January 2017 (60 months before, 12 after). Standard errors are clustered by metro, and I also ran a permutation test because only one metro was treated.

## Checks

- Naive comparison gave -0.182 because Philadelphia already bought less before the tax. The DiD estimate is -0.055.
- Placebo checks failed. Milk drinks (not taxed) changed by +0.098, and fake tax dates gave results almost as big as the real one.
- Dropping each comparison metro didn't change the sign.
- A hidden confounder explaining 5.4% of the remaining variance in both the tax and beverage volume would bring the estimate to zero.

## Threats

The data covers the whole metro but the tax only applies in the city, so the effect is probably diluted. Comparison metros can also have their own shocks, and people may have stockpiled before the tax.

## Recommendation

Keep the tax as is. Get more months of data and city-level sales before changing the rate.

## Files

- `app.py`: Streamlit dashboard
- `results.json`: estimate and standard errors the app uses
- `final_project_analysis.ipynb`: analysis
- `requirements.txt`
- `ai-appendix.pdf

Run the dashboard with `pip install -r requirements.txt` and `streamlit run app.py`.

To reproduce `results.json`: [python src/analysis.py]

## Video Presentation

🎥 [Watch the 5-minute recommendation brief](https://youtube.com/your-unlisted-link)

## Adversarial Q&A

Questions and defenses are documented in the [Issues tab](../../issues).
