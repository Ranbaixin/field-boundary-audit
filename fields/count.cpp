// Exact integer counting under the stated balanced field quotas.
// Compile with c++ -std=c++17 -O3 -fPIC -shared count.cpp -o count.so.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using I = std::int64_t;

struct Event {
    I distance;
    int parcel;
    bool operator<(const Event &o) const {return distance < o.distance;}
};
struct State {
    I singles[2]{};
    I pairs[2]{};
    I removed[2][2]{};
};
extern "C" void count_errors(int n, int d, int m, int target, const I *x, const I *donor, I *out) {
    assert(0<=target && target<80 && (m==1||m==8) && d<=30 && n>0);
    std::array<std::array<int,4>,80> banks{};
    State init[15]{};
    int true_class=(target/4)%2;
    for (int f=0; f<80; ++f) {
        if (f==target) continue;
        int patch=f/8;
        int role=patch==target/8?0:(f/40==target/40?1:2);
        banks[f]={role,patch+5,role<2?3:4,role==1?4:-1};
        int c=((f/4)%2==true_class)?0:1;
        for(int group:banks[f]) if(group>=0){
            State &a=init[group];
            a.pairs[c]+=m*a.singles[c];
            a.singles[c]+=m;
        }
    }
    std::vector<Event> events;
    events.reserve(79*m);
    std::fill(out,out+60,0);
    for(int i=0;i<n;++i) {
        events.clear();
        for(int j=0;j<80*m;++j) {
            if(j/m==target) continue;
            I dist=0;
            for(int c=0;c<d;++c) {
                const I v=x[i*d+c]-donor[j*d+c];
                dist+=v*v;
            }
            events.push_back({dist,j/m});
        }
        std::sort(events.begin(),events.end());
        State alive[15];
        std::copy(init,init+15,alive);
        I hits[15][4]{};
        int left[80];
        std::fill(left,left+80,m);
        int total=static_cast<int>(events.size());
        for(int begin=0;begin<total;) {
            int end=begin;
            int active=0;
            while(end<total && events[end].distance==events[begin].distance) {
                int f=events[end++].parcel;
                int c=((f/4)%2==true_class)?0:1;
                assert(left[f]>0);
                for(int group:banks[f]) if(group>=0){
                    active|=1<<group;
                    State &a=alive[group];
                    I delta=a.singles[c]-left[f];
                    a.singles[c]--;
                    a.pairs[c]-=delta;
                    a.removed[0][c]++;
                    a.removed[1][c]+=delta;
                }
                left[f]--;
            }
            while(active) {
                const int group=__builtin_ctz(static_cast<unsigned>(active));
                active &= active-1;
                State &a=alive[group];
                for (int k=0;k<2;++k) {
                    const I right=(k==0?a.singles[0]:a.pairs[0]);
                    I *lost=a.removed[k];
                    hits[group][2*k]+=lost[1]*(2*right+lost[0]);
                    hits[group][2*k+1]+=lost[1]*lost[0];
                    lost[0]=lost[1]=0;
                }
            }
            begin=end;
        }
        for(int g=0;g<15;++g){
            for (int c=0;c<2;++c) assert(alive[g].singles[c]==0 && alive[g].pairs[c]==0);
            for (int j=0;j<4;++j) out[4*g+j]+=hits[g][j];
        }
    }
}
