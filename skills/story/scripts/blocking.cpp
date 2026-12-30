// Draw three views of a shot as a local SVG. No files, network or media tools required.
// Input: aspect width height, vertical FOV, then x/y/z camera and target at both ends,
// then one pair of foot positions per actor. World is Y-up, in metres.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>

struct Point {
    double x, y, z;
    Point operator-(Point b) const { return {x-b.x,y-b.y,z-b.z}; }
    double dot(Point b) const { return x*b.x+y*b.y+z*b.z; }
    Point cross(Point b) const { return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x}; }
    Point unit() const {
        double d = std::sqrt(dot(*this));
        if (d < 1e-6) throw std::runtime_error("Degenerate view or vertical camera");
        return {x/d,y/d,z/d};
    }
};

double number() {
    double n;
    if (!(std::cin >> n) || !std::isfinite(n) || std::abs(n)>10000)
        throw std::runtime_error("Expected a finite number in range");
    return n;
}

Point point() { return {number(),number(),number()}; }

struct Path {
    Point start, end;
    Point at(double t) const {
        Point d = end-start;
        return {start.x+t*d.x,start.y+t*d.y,start.z+t*d.z};
    }
};

struct Mark { double x, y, r, depth; unsigned id; };

int main() try {
    double width = number(), height = number(), fov = number();
    if (height <= 0 || width/height < 0.25 || width/height > 4 || fov < 10 || fov > 120)
        throw std::runtime_error("Use a positive aspect between 1:4 and 4:1 and a 10 to 120 degree lens");
    Path eye{point(),point()}, aim{point(),point()};
    std::vector<Path> actors;
    while ((std::cin >> std::ws).peek() != EOF) {
        if (actors.size() == 12) throw std::runtime_error("At most 12 actors");
        actors.push_back({point(),point()});
    }
    if (actors.empty()) throw std::runtime_error("Supply at least one actor");
    const double w = 360*width/height, f = 180/std::tan(fov*std::acos(-1)/360);
    std::cout << "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 " << (w+12)*3
              << " 400' font-family='sans-serif' font-size='12' fill='white'>"
              << "<rect width='100%' height='100%' fill='#151723'/>";
    for (int i=0; i<3; ++i) {
        const double t = i*0.5;
        Point camera = eye.at(t), forward = (aim.at(t)-camera).unit();
        Point right = forward.cross({0,1,0}).unit(), up = right.cross(forward);
        std::vector<Mark> marks;
        unsigned missing = 0;
        for (unsigned j=0; j<actors.size(); ++j) {
            Point p = actors[j].at(t)-camera;
            p.y += 0.9; // centre of a 1.8 m standing proxy
            double z = p.dot(forward);
            if (z <= 0.1) { ++missing; continue; }
            double x = w/2+f*p.dot(right)/z, y = 180-f*p.dot(up)/z, r = 0.2*f/z;
            if (x-r < 0 || x+r > w || y-4.5*r < 0 || y+4.5*r > 360) ++missing;
            marks.push_back({x,y,r,z,j+1});
        }
        std::stable_sort(marks.begin(), marks.end(), [](Mark a, Mark b){return a.depth>b.depth;});
        std::cout << "<g transform='translate(" << 6+i*(w+12) << " 6)'><svg width='" << w
                  << "' height='360' overflow='hidden'><rect width='100%' height='100%' fill='#293044'/>"
                  << "<path stroke='#606880' d='M0 120h" << w << "M0 240h" << w
                  << "M" << w/3 << " 0v360M" << 2*w/3 << " 0v360'/>";
        for (auto m: marks) {
            std::cout << "<g transform='translate(" << m.x << " " << m.y << ") scale(" << m.r
                      << ")' fill='" << (m.id%2 ? "#ffc47b" : "#75dcdf")
                      << "'><circle cy='-3.5' r='1'/><rect x='-1' y='-2.3' width='2' height='6.8' rx='.5'/>"
                      << "<text y='.5' font-size='1.3' text-anchor='middle' fill='#151723'>" << m.id << "</text></g>";
        }
        std::cout << "</svg><text y='382'>" << i*50 << "%</text>";
        if (missing) std::cout << "<text x='38' y='382' fill='#ff9898'>crop " << missing << "</text>";
        std::cout << "</g>";
    }
    std::cout << "</svg>\n";
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
