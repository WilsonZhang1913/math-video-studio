# Eight formulas race to overflow — narration

44 seconds; 20 layers. Each racer starts at 2 and cycles through four operations. Exact integer > maximum finite float64 defines a finish; crossings are checked at whole layers, not interpolated frames.

- **0.2–3.8s:** Eight formulas. Twenty layers. Who reaches overflow first?
- **4.2–12.8s:** Each ball starts at two. Every layer applies the next highlighted operation, then the four-step cycle repeats.
- **13.2–21.7s:** Squaring multiplies a number by itself. Cubing uses three copies. Adding before a power can dramatically change the result.
- **22.2–30.8s:** The finish line is the largest finite sixty-four-bit float, about one point eight times ten to the three hundred eighth.
- **31.2–39.7s:** B crossed first at layer eleven. That's a computer limit, not infinity. Python integers keep these calculations exact beyond the line.
- **40.2–43.7s:** Twenty layers complete. Operation order made the difference.