// Integer weights for unequal candidate counts. Emit each uint128 as two uint64 limbs.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
using I = std::int64_t;
using U = std::uint64_t;
using Big = __uint128_t;
constexpr U M=U(1)<<23;
struct Record {
    I distance;
    int id;
    unsigned mass;
    bool operator<(const Record &other) const {return distance<other.distance;}
};
struct Bank {
    U total[2]{}, two[2]{}, singles_removed[2]{}, pairs_removed[2]{};
    void add(int c) {
        two[c]+=M*total[c];
        total[c]+=M;
    }
    void remove(int c,U field,U mass) {
        assert(total[c]>=field && field>=mass);
        U lost=(total[c]-field)*mass;
        assert(two[c]>=lost);
        two[c]-=lost;
        total[c]-=mass;
        singles_removed[c]+=mass;
        pairs_removed[c]+=lost;
    }
    void emit(Big *row) {
        row[0]+=Big(singles_removed[1])*(2*total[0]+singles_removed[0]);
        row[1]+=Big(singles_removed[1])*singles_removed[0];
        row[2]+=Big(pairs_removed[1])*(2*two[0]+pairs_removed[0]);
        row[3]+=Big(pairs_removed[1])*pairs_removed[0];
        for(int i=0;i<2;++i)singles_removed[i]=pairs_removed[i]=0;
    }
};
extern "C" void weighted(int n,int d,int target,const I *x,const I *donor,const I *sizes,U *output){
    assert(n>0 && n<=16384 && d<=30 && d>0 && target>=0 && target<80);
    int true_class=target/4%2;
    int wrong[80],kind[80];
    int start[81]{};
    Bank original[5]{};
    for(int j=0;j<80;++j){
        int a=wrong[j]=(j/4%2!=true_class);
        int g=kind[j]=(j/8==target/8?0:(j/40==target/40?1:2));
        assert(sizes[j]>=1 && sizes[j]<=16384);
        start[j+1]=start[j]+sizes[j];
        if(j!=target) {
            original[g].add(a);
            if(g<2)original[3].add(a);
            if(g>0)original[4].add(a);
        }
    }
    Big counters[5][4]{};
    std::vector<Record> records;
    records.reserve(start[80]);
    for(int q=0;q<n;++q){
        records.clear();
        for(int j=0;j<80;++j)if(j!=target) {
            unsigned equal=M/sizes[j];
            int r=M%sizes[j];
            for(int pos=start[j];pos<start[j+1];++pos){
                I dist=0;
                for(int k=0;k<d;++k){
                    I diff=x[q*d+k]-donor[pos*d+k];
                    dist+=diff*diff;
                }
                records.push_back({dist,j,equal+(pos-start[j]<r)});
            }
        }
        std::sort(records.begin(),records.end());
        U field[80];std::fill(field,field+80,M);
        Bank bank[5];std::copy(original,original+5,bank);
        int total=static_cast<int>(records.size());
        for(int i=0;i<total;){
            int end=i;
            unsigned affected=0;
            while(end<total && records[end].distance==records[i].distance){
                auto &v=records[end++];
                int j=v.id,a=wrong[j],g=kind[j];
                U l=field[j],m=v.mass;
                bank[g].remove(a,l,m);
                affected|=1u<<g;
                if(g<2){bank[3].remove(a,l,m);affected|=8u;}
                if(g>0){bank[4].remove(a,l,m);affected|=16u;}
                field[j]-=m;
            }
            while(affected){
                int g=__builtin_ctz(affected);
                bank[g].emit(counters[g]);
                affected&=affected-1;
            }
            i=end;
        }
        for(auto &b:bank)for(int a=0;a<2;++a)assert(!b.total[a] && !b.two[a]);
    }
    for(int i=0;i<5;++i)for(int j=0;j<4;++j){
        output[8*i+2*j]=U(counters[i][j]);
        output[8*i+2*j+1]=U(counters[i][j]>>64);
    }
}
