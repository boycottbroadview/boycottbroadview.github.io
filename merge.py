"""Merge together multiple CSV from a Google Maps scrape."""

import argparse
import csv
import dataclasses
import glob
import logging
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--input", default="data/inputs/*.csv")
parser.add_argument("--output", default="data/businesses.csv")
parser.add_argument("--columns", action="append", default=["name", "address", "phone", "link"])
parser.add_argument("--nofilter", action="store_true")


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

@dataclasses.dataclass
class SpecialCase:
    name: str
    address: str
    phone: str


SPECIAL_CASES = (
    SpecialCase("Walgreens", "Roosevelt Rd, Broadview, IL 60155", ""),
    SpecialCase("Village of Broadview Municipal Building", "2350 S 25th Ave, Broadview, IL 60155", ""),
    SpecialCase("Broadview Fire Department", "2400 S 25th Ave, Broadview, IL 60155", "(708) 343-6124"),
    SpecialCase("Broadview Police Department", "2350 S 25th Ave, Broadview, IL 60155", ""),
    SpecialCase("Broadview Public Works", "2734 S 9th Ave, Broadview, IL 60155", "(708) 681-3602"),
    SpecialCase("Broadview Village Clerks Office", "2350 S 25th Ave, Broadview, IL 60155", "(708) 681-3600"),
    SpecialCase("Broadview Village Square", "102 Broadview Village Square, Riverside, IL 60546", ""),
)

def main(args):
    inputs = glob.glob(args.input, recursive=True)
    logging.info("Reading Data from %s", inputs)
    dfs = [pd.read_csv(i) for i in inputs]
    df = pd.concat(dfs, ignore_index=True)
    logging.info("%d total places found", len(df))
    df = df.drop_duplicates("place_id")
    logging.info("%d unique places found", len(df))
    df = df.dropna(subset="address")
    logging.info("%d unique places with address info", len(df))
    df = df[df.address.str.contains("Broadview")]
    logging.info("%d unique places found constrained to broadview", len(df))
    df = df.fillna("")

    for sc in SPECIAL_CASES:
        df = df[~((df.name == sc.name) & (df.address == sc.address) & (df.phone == sc.phone))]

    logging.info("%d unique places found after removing special cases", len(df))

    if not args.nofilter:
      logging.info("Only using the following columns: '%s'", args.columns)
      df = df[args.columns]

    logging.info("Saving merged csv to '%s'", args.output)
    with open(args.output, "w") as wf:
        df.to_csv(wf, index=False, quoting=csv.QUOTE_ALL)



if __name__ == "__main__":
    args = parser.parse_args()
    main(args)
