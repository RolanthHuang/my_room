set -eu
mkdir -p cache/web
for spec in oak_veneer_03_diff:oak:1536 oak_veneer_03_nor_gl:oakN:1024 rough_linen_nor_gl:clothN:1024 rough_linen_diff:linen:1024; do
  IFS=: read -r f k width <<END
$spec
END
  ffmpeg -loglevel error -i studio/maps/${f}_2k.jpg -vf "scale=$width:-1:flags=lanczos" -q:v 2 -y cache/web/$k.jpg
done
ffmpeg -loglevel error -i studio/maps/city.exr -vf "tonemap=hable:desat=1,format=gbrp,eq=gamma=2.2" -q:v 2 -y cache/web/sky.jpg
cp assets/table/walnut-top.jpg cache/web/walnut.jpg
cp assets/sofas/fabrics/linen-gray.jpg cache/web/sofa.jpg
