"""Inline document corpus for the offline research pipeline demo.

A small collection of short, original, factual-generic documents about
heat pumps for home heating. Each document is a dict with:

    id    -- stable string identifier used for citations
    title -- human-readable title shown in the Sources list
    text  -- 3-6 sentences of body text that researchers "read"

The corpus is deliberately tiny so the whole pipeline runs offline in
milliseconds, but it is varied enough that different research
directions (efficiency, costs, comparisons, limitations, adoption)
retrieve different subsets of documents.
"""

CORPUS = [
    {
        "id": "hp-01",
        "title": "How a Heat Pump Moves Heat",
        "text": (
            "A heat pump does not generate heat by burning fuel; it moves "
            "existing heat from the outdoor air into a building using a "
            "vapor-compression refrigerant cycle. An outdoor coil absorbs "
            "low-grade heat, a compressor raises the refrigerant "
            "temperature, and an indoor coil releases the heat into the "
            "living space. Because electricity only drives the transfer "
            "mechanism, the delivered heat can exceed the electrical energy "
            "consumed. Reversing the cycle lets the same equipment provide "
            "cooling in summer."
        ),
    },
    {
        "id": "hp-02",
        "title": "Coefficient of Performance Explained",
        "text": (
            "The efficiency of a heat pump is expressed as the coefficient "
            "of performance, or COP, the ratio of heat delivered to "
            "electricity consumed. Typical air-source units achieve a "
            "seasonal COP between 2.5 and 4, meaning they deliver two and a "
            "half to four units of heat per unit of electricity. A gas "
            "furnace, by contrast, can never exceed an efficiency of 1 "
            "because it converts fuel to heat directly. COP falls as the "
            "outdoor temperature drops, since the machine must lift heat "
            "across a larger temperature difference."
        ),
    },
    {
        "id": "hp-03",
        "title": "Cold-Climate Performance",
        "text": (
            "Modern cold-climate heat pumps use variable-speed compressors "
            "and enhanced vapor injection to keep working at low outdoor "
            "temperatures. Field measurements show such units maintaining a "
            "COP above 1.5 even near minus 25 degrees Celsius. Heating "
            "capacity does decline in extreme cold, so systems in harsh "
            "climates are often sized for the coldest expected week or "
            "paired with supplemental heat. Purpose-built cold-climate "
            "models are labeled and rated separately from standard "
            "equipment."
        ),
    },
    {
        "id": "hp-04",
        "title": "Defrost Cycles and Winter Operation",
        "text": (
            "In cold, humid weather frost accumulates on the outdoor coil "
            "and the unit must periodically reverse into a defrost cycle. "
            "Defrost briefly reduces heating output and can push cool air "
            "indoors if backup heat is not staged correctly. Frequent "
            "defrosting lowers seasonal efficiency by a few percent. Good "
            "controls minimize unnecessary defrost cycles by sensing actual "
            "frost buildup rather than running on a fixed timer."
        ),
    },
    {
        "id": "hp-05",
        "title": "Upfront Installation Costs",
        "text": (
            "Installed costs for an air-source heat pump range from "
            "moderate for a single ductless unit to substantially higher "
            "for a whole-home ducted system. Cold-climate models and homes "
            "that need electrical panel upgrades sit at the top of the "
            "range. Replacing both a furnace and an air conditioner at once "
            "improves the economics, since one heat pump does both jobs. "
            "Quotes vary widely between contractors, so multiple bids are "
            "recommended."
        ),
    },
    {
        "id": "hp-06",
        "title": "Operating Costs Versus Gas",
        "text": (
            "Whether a heat pump costs less to run than a gas furnace "
            "depends on local electricity and gas prices and on the unit's "
            "seasonal efficiency. Where electricity is cheap relative to "
            "gas, heat pumps usually win on operating cost; where the price "
            "ratio is unfavorable, gas can remain cheaper despite its lower "
            "efficiency. Dual-fuel setups switch to gas only during the "
            "coldest hours to optimize running cost. Electricity rate plans "
            "designed for electrification can shift the balance further "
            "toward the heat pump."
        ),
    },
    {
        "id": "hp-07",
        "title": "Heat Pumps Compared With Gas Furnaces",
        "text": (
            "A gas furnace delivers hotter supply air and is unaffected by "
            "outdoor temperature, while a heat pump delivers milder air for "
            "longer periods at far higher efficiency. On carbon emissions "
            "the comparison favors the heat pump wherever the electric grid "
            "is not dominated by coal. Furnaces require a gas connection, "
            "combustion venting, and carry indoor combustion-safety "
            "considerations that heat pumps avoid. Comfort preferences "
            "differ: some occupants prefer steady gentle heat, others miss "
            "the blast of hot air."
        ),
    },
    {
        "id": "hp-08",
        "title": "Grid Impact of Widespread Adoption",
        "text": (
            "Large-scale heat pump adoption shifts winter heating demand "
            "onto the electric grid and can create new winter peak loads. "
            "Utilities model these peaks carefully because the coldest "
            "mornings coincide with the lowest heat pump efficiency. "
            "Demand-response programs, thermal storage, and smart "
            "thermostats can flatten the peak. Grid planners generally find "
            "the added load manageable when adoption ramps up gradually "
            "alongside efficiency programs."
        ),
    },
    {
        "id": "hp-09",
        "title": "Refrigerants and Global Warming Potential",
        "text": (
            "Most installed heat pumps use the refrigerant R-410A, which "
            "has a high global warming potential if it leaks. Newer "
            "equipment is moving to lower-GWP options such as R-32 and the "
            "natural refrigerant propane, known as R-290. Leak-tight "
            "installation and proper end-of-life recovery keep refrigerant "
            "emissions small compared with the carbon savings from "
            "displaced fuel combustion. Many regions are phasing down "
            "high-GWP refrigerants through regulation."
        ),
    },
    {
        "id": "hp-10",
        "title": "Incentives and Rebates",
        "text": (
            "Many governments and utilities offer tax credits, "
            "point-of-sale rebates, or low-interest financing for heat pump "
            "installation. Incentives are often larger for cold-climate "
            "certified models and for households replacing fossil-fuel "
            "heating. Stacking a utility rebate with a national tax credit "
            "can offset a substantial share of the upfront cost. Installers "
            "frequently handle the paperwork, but eligibility rules differ "
            "by region and by household income."
        ),
    },
    {
        "id": "hp-11",
        "title": "Noise Levels",
        "text": (
            "Modern outdoor heat pump units are rated between roughly 45 "
            "and 60 decibels, comparable to a quiet conversation or a "
            "dishwasher. Variable-speed compressors run at low speed most "
            "of the time, which keeps typical noise well below the rated "
            "maximum. Placement away from bedroom windows and property "
            "lines, plus vibration-isolating mounts, addresses most noise "
            "complaints. Indoor ductless heads are usually quieter than the "
            "blower of a conventional furnace."
        ),
    },
    {
        "id": "hp-12",
        "title": "Sizing and Installation Quality",
        "text": (
            "Correct sizing based on a room-by-room heat-loss calculation "
            "matters more for heat pumps than for routinely oversized "
            "furnaces. An oversized heat pump short-cycles, wearing "
            "components and hurting comfort, while an undersized unit leans "
            "too heavily on backup heat. Duct condition, refrigerant "
            "charge, and airflow settings all measurably affect delivered "
            "efficiency. Choosing an experienced installer is widely "
            "considered the single biggest factor in real-world "
            "performance."
        ),
    },
    {
        "id": "hp-13",
        "title": "Backup and Dual-Fuel Strategies",
        "text": (
            "Homes in severe climates often pair a heat pump with a backup "
            "heat source. Electric resistance strips are simple but "
            "expensive to run, while dual-fuel systems keep an existing gas "
            "furnace for the coldest snaps. A well-tuned changeover "
            "temperature lets the heat pump cover the vast majority of "
            "annual heating hours. Backup sizing should reflect the true "
            "design load of the house, not worst-case guesswork."
        ),
    },
    {
        "id": "hp-14",
        "title": "Lifespan and Maintenance",
        "text": (
            "Air-source heat pumps typically last 12 to 18 years, similar "
            "to a central air conditioner, while gas furnaces often last "
            "somewhat longer. Because a heat pump runs in both heating and "
            "cooling seasons, it accumulates more operating hours per year. "
            "Maintenance is modest: clean filters, keep outdoor coils "
            "clear, and schedule an occasional professional check of the "
            "refrigerant charge. Units in coastal or harsh environments "
            "benefit from coated coils and regular rinsing."
        ),
    },
]

CORPUS_BY_ID = {doc["id"]: doc for doc in CORPUS}
