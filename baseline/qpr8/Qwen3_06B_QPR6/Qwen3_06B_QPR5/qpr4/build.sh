set -e
g++ -O3 -march=native -ffast-math -shared -fPIC omp.cpp -o omp.so
g++ -std=c++20 -O3 -march=native -ffp-contract=off -fPIC -shared codec.cpp -o codec.so
g++ -shared -fPIC -O3 order.cpp -o order.so
