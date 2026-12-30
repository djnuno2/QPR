g++ -std=c++20 -O3 -march=native -ffp-contract=off -fPIC -shared codec.cpp -o codec.so
g++ -std=c++20 -O3 -fPIC -shared rank.cpp -o rank.so
