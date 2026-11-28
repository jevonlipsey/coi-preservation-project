#!/bin/zsh
# Talk videos (analysis/review/videos/). Each takes ~10 min. Run from repo root.
set -e
G=analysis/gallery; R=cog/county_55_coi_0; V=analysis/review/videos; mkdir -p $V
python analysis/review/make_video.py $V/lever_metric.mp4 "Same communities, two ways to measure" "Resident-submitted communities · Congress · 2020 presidential votes" \
  "Pressure to raise TCP=$G/tcp/src_resident/$R/colorado_cog_src_resident_simple_37_5_test_weights_750000_v1" \
  "Pressure to reduce split count=$G/cs/src_resident/$R/colorado_cog_src_resident_simple_cs_37_5_test_weights_750000_v1"
python analysis/review/make_video.py $V/lever_communities.mp4 "Same metric, different communities" "TCP pressure · Congress · 2020 presidential votes" \
  "Preserve resident submissions=$G/tcp/src_resident/$R/colorado_cog_src_resident_simple_37_5_test_weights_750000_v1" \
  "Preserve economic layers=$G/tcp/src_economic/$R/colorado_cog_src_economic_simple_37_5_test_weights_750000_v1"
if [[ -f analysis/results/tcp/src_economic_small/$R/colorado_cog_src_economic_small_simple_37_5_test_weights_750000_v1.parquet || $(wc -l < analysis/results/tcp/src_economic_small/$R/colorado_cog_src_economic_small_simple_37_5_test_weights_750000_v1.csv 2>/dev/null || echo 0) -gt 750000 ]]; then
python analysis/review/make_video.py $V/denver_basin.mp4 "With and without the Denver Basin" "TCP pressure on the economic layers · Congress · 2020 presidential votes" \
  "All economic layers=$G/tcp/src_economic/$R/colorado_cog_src_economic_simple_37_5_test_weights_750000_v1" \
  "Without communities bigger than a district=$G/tcp/src_economic_small/$R/colorado_cog_src_economic_small_simple_37_5_test_weights_750000_v1"
fi
echo videos done
