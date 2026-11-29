from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT='Computer_Networks_Complete_Study_Guide.docx'
d=Document(); sec=d.sections[0]; sec.top_margin=Inches(.65); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.72); sec.right_margin=Inches(.72)
styles=d.styles
styles['Normal'].font.name='Calibri'; styles['Normal'].font.size=Pt(9.5)
styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'),'Calibri')
for s,size,col in [('Title',26,'17365D'),('Heading 1',19,'17365D'),('Heading 2',14,'1F4E79'),('Heading 3',11,'2874A6')]:
 st=styles[s]; st.font.name='Calibri'; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(col)
 st._element.rPr.rFonts.set(qn('w:eastAsia'),'Calibri')
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('Computer Networks | Semester Exam Study Guide').font.size=Pt(8)

def title(t,sub=None):
 d.add_heading(t,0)
 if sub: p=d.add_paragraph(sub); p.style='Subtitle'
def h(t,l=1): d.add_heading(t,l)
def p(t='',boldlead=None):
 para=d.add_paragraph()
 if boldlead and t.startswith(boldlead): para.add_run(boldlead).bold=True; para.add_run(t[len(boldlead):])
 else: para.add_run(t)
 return para
def bullets(items):
 for x in items: d.add_paragraph(x,style='List Bullet')
def numbered(items):
 for x in items: d.add_paragraph(x,style='List Number')
def table(headers,rows,widths=None):
 t=d.add_table(rows=1, cols=len(headers)); t.style='Light Shading Accent 1'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,x in enumerate(headers): t.rows[0].cells[i].text=x
 for row in rows:
  cells=t.add_row().cells
  for i,x in enumerate(row): cells[i].text=str(x); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for row in t.rows:
  for cell in row.cells:
   for para in cell.paragraphs:
    para.paragraph_format.space_after=Pt(2)
    for run in para.runs: run.font.size=Pt(8.5)
 return t
def qa(q,a):
 x=d.add_paragraph(); x.paragraph_format.space_after=Pt(1); x.add_run(q).bold=True
 y=d.add_paragraph(a); y.paragraph_format.left_indent=Inches(.18); y.paragraph_format.space_after=Pt(5)
def mcq(keys,note=None):
 table(['Q','Correct option / answer'],[(i+1,v) for i,v in enumerate(keys)])
 if note: p('Source note: '+note)
def worked(name,given,steps,answer):
 h(name,3); p('Given: '+given)
 for s in steps: p(s)
 p('Answer: '+answer,boldlead='Answer:')

title('Computer Networks Complete Study Guide','Five-unit exam preparation | Simple explanations | 1-mark keys | 2-mark answers | 7/14-mark frameworks | Worked numericals')
p('How to study: First learn the short rules and diagrams, then solve the worked examples without looking. For 7-mark answers, write a definition, a labeled diagram or sequence, the working, and a brief comparison or application. For 14 marks, expand each subpart with examples and a conclusion. The question bank repeats several long-answer themes; the model answers below are grouped by topic, and the index maps every Part C prompt to its matching answer.')
p('The source PDF contains several blank figures/equations and incomplete numerical data. Those prompts are identified as incomplete; no missing values have been invented. Where possible, a valid method or a complete parallel example is provided.')
h('Fast formula sheet',1)
table(['Topic','Formula / rule'],[
('Transmission delay','Tt = packet length L (bits) / link rate R (bits/s)'),('Propagation delay','Tp = distance d (m) / propagation speed v (m/s)'),('Bandwidth-delay product','BDP = bandwidth × one-way propagation delay (bits in flight); use RTT if the question asks a full round-trip window'),('Store-and-forward, one packet','Across k links: kL/R + sum of propagation delays'),('Pipelined packets, equal links','Approximate total = (k + P - 1)L/R + kTp for P packets and k links'),('IPv4 subnet','Host bits h = 32-prefix; addresses=2^h; usual usable hosts=2^h-2'),('IPv4 fragment','Max fragment payload = floor((MTU-header)/8)×8; offset = original payload bytes before fragment / 8'),('Stop-and-wait utilization','U = Tt/(Tt+2Tp) when ACK time is negligible and no errors'),('Sliding window utilization','U = min(1, W×Tt/(Tt+2Tp)); W needed ≈ ceil(1+2Tp/Tt)'),('CRC','Append r zero bits (r=generator degree), divide modulo-2, append r-bit remainder'),('Hamming parity bits','Choose r so 2^r ≥ m+r+1'),('Checksum','Add words using one’s-complement arithmetic; complement the sum; receiver total including checksum should be all 1s')])

units=[
('UNIT I | Introduction and Physical Layer',
 ['a','Cannot determine from extracted PDF: matching diagram is missing','c','c','c','a (600,000 bits)','d','c','c','b (10 ms)','d','b','c','c','c (1 s)','c','d (38 ms)','b (TCP)','b','c (Message)'],
 [
('Define a computer network and state its goals.','A computer network is a set of autonomous devices connected so they can exchange data. Main goals: resource sharing, communication, reliability through alternate resources, and lower cost.'),
('OSI and TCP/IP models','OSI has seven reference layers. TCP/IP is commonly shown as four layers: Link, Internet, Transport, Application. TCP/IP combines OSI Session/Presentation with Application and combines Physical/Data Link with Link.'),
('OSI layers, bottom to top','Physical: bits/signals; Data Link: frames and local delivery; Network: IP addressing/routing; Transport: process-to-process delivery; Session: dialog; Presentation: format/encryption/compression; Application: network services.'),
('Protocol layering','Breaks communication into modules with defined services and interfaces. Each layer uses the layer below, adds its own control information, and serves the layer above. It simplifies design and supports interoperability.'),
('Circuit vs packet switching','Circuit switching reserves an end-to-end path and capacity before communication; predictable but wastes idle capacity. Packet switching shares links dynamically; efficient and robust, but delay can vary.'),
('Bandwidth vs throughput','Bandwidth is the link’s nominal capacity; throughput is the useful rate actually delivered. Overhead, congestion, retransmissions, and competing traffic make throughput lower.'),
('Virtual circuit','A logical route is established first; packets carry a short virtual-circuit identifier and follow that route. Examples: Frame Relay and ATM; MPLS uses a related label-switched approach.'),
('Guided media examples','UTP: Ethernet LAN; STP: noisy industrial link; coaxial: cable broadband; optical fiber: high-speed backbone. Guided signals travel in a physical path; unguided signals travel through air or space.'),
('TCP/IP layers and addressing','Link uses MAC addresses on a local link; Internet uses IP addresses across networks; Transport uses port numbers for processes; Application uses names/identifiers such as DNS names.'),
('Flow, routing, end-to-end layers','Adjacent-node framing/flow control: Data Link. Routing/logical addressing: Network. Reliable end-to-end delivery: Transport.'),
('BDP','BDP is the bits that can be in flight on a link, bandwidth multiplied by one-way propagation delay. It indicates how much data may need to be outstanding to keep a long-delay link busy.'),
('Performance factors','Bandwidth, propagation delay, transmission delay, processing/queueing delay, loss/error rate, jitter, and offered load determine user-perceived performance.'),
('Common commands','ping tests reachability/RTT; traceroute shows hops; ipconfig/ifconfig displays interface configuration; netstat shows sockets; arp shows local IP-MAC mappings; nslookup queries DNS.'),
('OSI vs TCP/IP','OSI is a conceptual seven-layer reference model. TCP/IP is the deployed Internet architecture and protocol suite, often described in four layers; its boundaries do not map one-to-one to OSI.'),
('Fiber vs copper','Fiber carries light, supports high bandwidth and long distances, and resists electromagnetic interference. Copper is cheaper/easier for short links but is more distance- and interference-sensitive.')]),
('UNIT II | Data Link and MAC',
 ['b','d','c','c','b','c','b','a','b','c','c','b','(likely FHSS; option c is the closest but wording is nonstandard)','b','b','a','b','b (2^n - 1)','b','c'],
 [
('DLC services','Framing, physical/MAC addressing, flow control, error detection/recovery, and medium access on shared links.'),
('Connection-oriented vs connectionless DLC','Connection-oriented link service establishes a logical relationship and can number/acknowledge frames (HDLC in acknowledged mode). Connectionless service sends independent frames without a link-level delivery guarantee (basic Ethernet).'),
('HDLC frame fields','Flag 01111110 | Address | Control | Information | FCS | Flag. Address identifies station; Control identifies I/S/U frame and sequence/control bits; Information carries user data; FCS detects errors. Bit stuffing prevents data from imitating the flag.'),
('Stop-and-Wait vs Go-Back-N','Stop-and-Wait allows one outstanding frame, is simple but inefficient on long-delay links. Go-Back-N pipelines up to W frames; cumulative ACKs are used, but a loss causes retransmission of the missing and later outstanding frames.'),
('CRC','Treat the bit strings as polynomials over GF(2); XOR division has no carries/borrows. Append generator-degree zeros, divide, append remainder. Receiver divides the whole codeword; zero remainder means no detected error.'),
('CSMA/CD and CSMA/CA','CSMA/CD listens while transmitting and detects collisions on shared wired Ethernet, then jams and backs off. Wi-Fi uses CSMA/CA because a radio cannot reliably detect a collision while transmitting; it waits, backs off, uses ACKs, and may use RTS/CTS.'),
('Sliding window limits','With n-bit sequence numbers, Go-Back-N sender window ≤2^n−1. Selective Repeat needs sender and receiver windows ≤2^(n−1) to avoid old/new sequence ambiguity.'),
('LLC and MAC','LLC multiplexes network-layer protocols and provides a common logical interface. MAC handles local framing/addressing and controls access to the particular medium.'),
('Selective Repeat behavior','Receiver accepts and buffers correctly received out-of-order frames, ACKs each, and sender retransmits only missing/expired frames. Once the gap is filled, buffered frames are delivered in order.'),
('Hidden terminal / RTS-CTS','Two senders may hear the AP but not each other, so both transmit and collide at the AP. RTS/CTS reserves the medium: nodes hearing CTS defer for its announced duration.'),
('Bridge/switch learning','Learn source MAC → incoming port. Known destination: forward only on its port; same incoming port: filter; unknown or broadcast destination: flood other ports. Entries age out.'),
('Hub vs switch','Hub is Layer 1 and repeats bits to every port; one collision domain. Switch is Layer 2, learns MAC addresses, forwards selectively, and each port is its own collision domain.'),
('Ethernet and Wi-Fi','Ethernet is IEEE 802.3; Wi-Fi is IEEE 802.11 and uses CSMA/CA. Standard Ethernet minimum frame is 64 bytes including header and FCS.'),
('Bluetooth topologies','Piconet: one central/master and up to seven active peripheral/slave devices in classic Bluetooth. Scatternet: devices participate across multiple piconets; coordination/scheduling is more complex.'),
('STP','Spanning Tree Protocol elects a root bridge, chooses one root port per non-root bridge, and designated ports per segment. Redundant loop links are blocked to stop broadcast storms; a failed active path can be recalculated.')]),
('UNIT III | Network Layer and IP',
 ['b','b','b (2^21)','d','b','d (10.12.2.0/23)','c','c','b (RIP)','c (16 addresses)','a','a','b','a','b','c','b (UDP port 67 server)','a','b','a'],
 [
('Classful vs CIDR','Classful uses fixed A/B/C boundaries. CIDR uses arbitrary prefix lengths such as /27, reduces address waste, and allows route aggregation.'),
('Internetworking','Routers connect different link technologies and forward IP packets between networks using routing tables and a common network-layer protocol.'),
('/28 subnet','Mask 255.255.255.240; 16 addresses per block; typically 14 usable hosts. Number of subnets depends on the starting prefix: from /24, four borrowed bits create 16 subnets.'),
('At least six subnets and 25 hosts','Need 5 host bits (30 usable), so /27 mask 255.255.255.224. From /24 this gives eight /27 subnets, each with 30 usable hosts.'),
('IPv4 vs IPv6 headers','IPv4 base header 20–60 bytes, 32-bit addresses, header checksum and router fragmentation. IPv6 fixed 40-byte base header, 128-bit addresses, no header checksum; routers do not fragment, and extension headers carry optional functions.'),
('Public vs private IP','Public addresses are globally routable. Private IPv4 blocks: 10/8, 172.16/12, 192.168/16; they need NAT or a proxy to reach public Internet services.'),
('FLSM vs VLSM','FLSM gives all subnets equal size. VLSM allocates different prefix lengths to fit different host needs; allocate largest subnet first and keep blocks aligned.'),
('Split horizon','Do not advertise a route back through the interface on which it was learned. Poisoned reverse advertises it back with infinite metric. Both reduce distance-vector loops.'),
('Longest-prefix routing','Compare the destination with each route prefix and select the matching route with the most prefix bits; use default only if no specific route matches.'),
('OSPF computation','Discover neighbors with Hello; exchange/flood LSAs to synchronize link-state databases; run Dijkstra SPF to build the shortest-path tree and routing table.'),
('BGP path vector','BGP advertises reachable prefixes with attributes including AS_PATH. It supports policy-based inter-domain routing; a router rejects a route containing its own AS number.'),
('ARP','For local destination: broadcast ARP request for target IP; owner unicasts its MAC in reply; sender caches mapping. For remote destination, ARP resolves the default gateway MAC instead.'),
('RIP metric','RIP uses hop count; 15 is maximum reachable and 16 means unreachable. This small limit and slow convergence restrict its scale.'),
('DHCP DORA','Discover (client broadcast), Offer (server proposal), Request (client selects), Acknowledge (server grants lease). DHCP server UDP 67; client UDP 68.'),
('ICMP and traceroute','ICMP reports IP errors/diagnostics. Traceroute sends probes with TTL 1,2,3...; each expiring router returns Time Exceeded, revealing one hop.'),
('NAT','Static: fixed one-to-one; dynamic: temporary mapping from public pool; PAT: many private hosts share one public IP using distinct transport ports.'),
('Default gateway','Host sends off-subnet packets to its configured router. It first checks the destination against its own subnet mask.'),
('Subnetting process','Pick enough host bits h for 2^h−2 ≥ needed hosts; prefix=32−h. Allocate aligned blocks largest-first; record network, first/last usable, and broadcast.'),
('IPv4 fragmentation','Fragment payloads in multiples of 8 bytes except final fragment. Every fragment has the same Identification; MF=1 except last; offset is measured in 8-byte units.'),
('Routing algorithms','Distance vector exchanges neighbor distances (Bellman-Ford); link state floods topology and runs SPF (OSPF); BGP exchanges AS paths between autonomous systems.')]),
('UNIT IV | Transport, Congestion Control and QoS',
 ['d','b','a','b','b','c','a','c','c','d','b (6 fragments, 116 bytes)','b','c','b','a','b','c','Cannot determine: matching columns are missing','b','b'],
 [
('TCP vs UDP','TCP is connection-oriented, reliable, ordered, and includes flow/congestion control. UDP is connectionless, has an 8-byte header, and offers no delivery/order guarantee; useful when low delay or app-level control is preferred.'),
('UDP header','Source port, destination port, length (header+data), checksum; each is 16 bits, total 8 bytes.'),
('TCP sequence and ACK','Sequence number identifies the first byte in a segment. ACK number is the next byte expected, cumulatively acknowledging prior bytes.'),
('Three-way handshake','SYN with client ISN; SYN-ACK with server ISN and ACK of client; ACK confirms server ISN. Options can negotiate MSS, window scaling, and other capabilities.'),
('Congestion window','cwnd limits in-flight data to protect the network. ssthresh separates slow start from congestion avoidance. Effective send window is min(cwnd, receiver advertised window).'),
('Three duplicate ACKs / timeout','Reno commonly fast retransmits after three duplicate ACKs and reduces threshold about halfway, then fast recovery. A timeout is stronger evidence of congestion: set threshold about half and restart cwnd at 1 MSS.'),
('Flow vs congestion control','Flow control protects receiver buffer (rwnd). Congestion control protects the network (cwnd). Sender limits outstanding bytes by min(rwnd,cwnd).'),
('AIMD','Additive increase grows cwnd roughly 1 MSS per RTT in congestion avoidance. Multiplicative decrease cuts cwnd, commonly in half, on congestion signal.'),
('QoS metrics','Bandwidth/throughput, delay, jitter (delay variation), and loss. Voice/video need bounded delay and jitter, adequate rate, and low loss.'),
('IntServ and DiffServ','IntServ reserves per-flow resources, typically signaled with RSVP; fine-grained but state-heavy. DiffServ marks packets into classes at network edges; routers apply per-hop behaviors such as EF/AF; scales better.'),
('Leaky vs token bucket','Leaky bucket smooths output to a fixed rate and queues/drops overflow. Token bucket accumulates tokens at rate r up to capacity B, permitting bursts up to B while limiting long-term average.'),
('RED','Random Early Detection probabilistically drops/marks packets before a queue is full, encouraging responsive senders to reduce load.'),
('Max-min fairness','Increase all allocations equally until a flow’s demand is met; freeze that flow and divide remaining capacity among the others.'),
('Network traffic analysis','Measure throughput, RTT, latency, jitter, packet loss, utilization, flow counts, and queue depth. Loss rate=(sent−received)/sent×100%; RTT is send-to-reply time.'),
('TCP services','Process multiplexing via ports; segmentation/reassembly; reliable ordered byte stream; checksum; acknowledgements/retransmissions; flow and congestion control; full-duplex connection.')]),
('UNIT V | Application Layer',
 ['c (SMTP app; BGP network; TCP transport; PPP data link)','b','d (domain names)','b (TCP/80)','a (4,2,1,3)','d','b (DNS commonly uses UDP)','c','c','b (passive)','a','c','b','b (301)','a','c','c (RTP)','b','a','c'],
 [
('DNS hierarchy','Stub resolver asks recursive resolver; resolver queries root, TLD, then authoritative server as needed. Records are cached according to TTL. DNS maps names to records, commonly A/AAAA addresses.'),
('SMTP, IMAP, POP3','SMTP submits and relays outgoing mail. IMAP accesses/synchronizes server-side mail and folders. POP3 retrieves mail, often for local storage.'),
('MIME','Adds content type, multipart boundaries, and transfer encodings such as Base64 so attachments and non-ASCII content can travel through email systems.'),
('HTTP connections','Non-persistent HTTP uses a separate TCP connection per object. Persistent HTTP reuses a connection for multiple request/response exchanges.'),
('FTP','Separate control and data connections. Active mode has server initiate data connection; passive mode has client initiate both, generally friendlier to NAT/firewalls.'),
('Telnet vs SSH','Telnet remote terminal sends plaintext. SSH encrypts authentication and session data and should be used for secure administration.'),
('REST','Resource-oriented, uniform interface, stateless requests, cacheable responses, layered system; often uses HTTP methods and JSON. Stateless requests carry needed context.'),
('HTTP and HTTPS','HTTP transfers web requests/responses. HTTPS is HTTP protected by TLS, which authenticates the server and encrypts/integrity-protects traffic.'),
('Multimedia','Streaming/interactive audio-video uses codecs and often RTP/RTCP; RTSP can control sessions. Real-time calls prioritize low delay/jitter; buffering improves smooth playback but adds delay.'),
('DNS queries','Recursive: queried resolver returns final answer, doing further work. Iterative: each server returns answer or referral; requester continues. Cache TTL controls reuse period.'),
('WWW access','Resolve domain using DNS; establish transport (TCP for HTTP/1.1 and HTTP/2, QUIC over UDP for HTTP/3); establish TLS for HTTPS; send HTTP request; receive HTML and fetch referenced assets.')])]

for name,keys,qas in units:
 d.add_page_break(); h(name,1)
 h('Part A | 1-mark multiple choice',2); mcq(keys,'Where the source question refers to an absent diagram/table or has a malformed choice, the item is flagged instead of guessed.')
 h('Part B | 2-mark short answers',2)
 for q,a in qas: qa(q,a)

d.add_page_break(); h('Part C | 7/14-mark answer bank',1)
p('Use these complete answer frameworks for long answers. For a 14-mark question split into two 7-mark parts, answer both frameworks fully. If the paper asks a single 14-mark question, combine the relevant sections and add a diagram, example, advantages, limitations, and conclusion.')

h('Unit I | Long-answer frameworks',2)
qa('OSI and TCP/IP communication (7 marks)','Draw two stacked layer columns. Explain encapsulation at sender (data→segment→packet→frame→bits), transmission across links, then decapsulation at receiver. Name each layer’s task and identify TCP/IP as the practical Internet suite and OSI as the seven-layer reference model.')
qa('Protocol layering and encapsulation (7 marks)','Define layering and peer protocols; show [Application data]→[TCP header|data]→[IP header|segment]→[Link header|packet|trailer]. Explain service interfaces, modularity, interoperability, independent updates, and the cost of headers/extra processing.')
qa('Switching methods (7 marks)','Circuit: setup→reserved path→data→release. Datagram packet: each packet independently routed and may reorder. Virtual circuit: setup logical route, label each packet, forward on same route, release. Compare setup, resource reservation, delay, ordering, utilization, and failure behavior.')
qa('Physical layer, media and performance (7 marks)','Describe bit/signal encoding, data rate, timing, connectors, topology, and physical interfaces. Compare twisted pair, coax, fiber, radio/microwave/satellite by cost, reach, bandwidth, and interference. Define Tt, Tp, processing and queueing delay; explain throughput, loss, and BDP.')
qa('Network commands (7 marks)','Give syntax/examples and interpretation: ping host tests ICMP reachability/RTT; traceroute host reveals hops; ipconfig/ifconfig checks address/mask/gateway; netstat checks sockets; arp -a inspects local neighbor cache; nslookup name checks DNS. Explain how results isolate link, routing, or name-resolution faults.')

h('Unit II | Long-answer frameworks',2)
qa('HDLC operation and reliability (7 marks)','Draw Flag|Address|Control|Information|FCS|Flag. Explain I frames carry numbered data, S frames acknowledge/control flow, U frames manage links. Bit stuffing preserves flags. FCS detects corruption; sequence numbers, ACK/NAK, timers, and retransmission recover loss in acknowledged mode.')
qa('ARQ comparison (7 marks)','Stop-and-Wait sends one frame and waits; simplest, low utilization. Go-Back-N pipelines W≤2^n−1 and uses cumulative ACK; on loss resend missing plus later outstanding frames. Selective Repeat accepts/buffers out of order and retransmits only missing; window ≤2^(n−1), higher buffering/complexity. Add a timeline for the asked loss pattern.')
qa('Ethernet switch learning and STP (7 marks)','Show source MAC learning and destination forwarding, filtering, or flooding; explain table aging. In a loop, STP elects root bridge, selects root/designated ports, blocks redundant ports, and recalculates after failure to prevent broadcast storms.')
qa('CSMA/CD and CSMA/CA (7 marks)','For CD: sense idle, transmit, monitor collision, send jam, stop, binary exponential backoff, retry. For CA: DIFS, random backoff, transmit, SIFS, ACK; optional RTS/CTS announces reservation and addresses hidden terminals. Explain collision detection is practical on shared wire but difficult in radio.')
qa('CRC/Hamming/checksum (7 marks)','CRC: append generator-degree zeros, XOR divide, append remainder; verify by zero remainder. Hamming: choose parity count r with 2^r≥m+r+1, place parity at positions 1,2,4..., compute even parity, syndrome gives error position. Internet checksum: one’s-complement sum and complement; receiver checks all ones. Contrast burst-error detection strengths.')
qa('Wi-Fi and Bluetooth (7 marks)','IEEE 802.11 uses CSMA/CA, interframe spacing, random backoff, ACK, optional RTS/CTS. Explain hidden/exposed terminal. Bluetooth uses short-range 2.4-GHz frequency hopping; describe piconet central/peripherals and scatternet links plus coordination constraints.')

h('Unit II | Worked link-layer calculations',2)
worked('CRC for data 110001011, generator 1001','Generator degree=3, so append three zeros',[
'Dividend=110001011000. Divide by 1001 using XOR long division (no carries).',
'The final three-bit remainder is 100.',
'Transmit data followed by remainder. At receiver, divide the complete codeword by 1001; zero remainder indicates no detected error.'], 'Remainder 100; codeword 110001011100.')
worked('CRC for data 1010111101, generator 1101','Generator degree=3',[
'Append three zeros: 1010111101000.',
'Modulo-2 division by 1101 gives remainder 101.',
'Codeword=1010111101 followed by 101. If the seventh transmitted bit is inverted, the received remainder is nonzero (for this bit error, syndrome/remainder 110), so the receiver detects corruption.'], 'CRC bits 101; transmitted codeword 1010111101101.')
worked('CRC for data 1101011011, generator 1011','Generator degree=3',[
'Append 000: 1101011011000.',
'Modulo-2 divide by 1011 to obtain remainder 100.',
'Codeword=1101011011100. Flipping bit 4 produces a nonzero remainder (011), so the error is detected. CRC catches all burst errors no longer than its degree and detects most longer bursts.'], 'CRC bits 100; codeword 1101011011100; fourth-bit corruption is detected.')
worked('Hamming code for 11110010 with even parity','8 data bits; parity positions 1,2,4,8 using left-to-right 1-based positions',[
'Find r: 2^r≥m+r+1. r=4 works because 16≥8+4+1. Total code length=12.',
'Place data bits in non-power-of-two positions 3,5,6,7,9,10,11,12. Compute each parity bit so its covered positions have even parity.',
'Codeword (positions numbered left to right)=001111110010.',
'If bit 6 flips, received word=001110110010. Parity checks for positions 1,2,4 produce syndrome 0110₂=6. Flip bit 6 back; extract data positions to recover 11110010.'], '4 parity bits; codeword 001111110010; syndrome 6; corrected data 11110010.')
worked('8-bit one’s-complement checksum','Words: 10110110, 01101001, 11011000, 00010111',[
'Add with end-around carry: 10110110+01101001=1 00011111; wrap carry to get 00100000.',
'Add 11011000: 11111000. Add 00010111: 1 00001111; wrap carry gives 00010000.',
'Complement the final sum: checksum=11101111.',
'At receiver replace final word by received 00010110 and add all four data words plus checksum. The total is 11111110, not all ones, so error is detected. A checksum can miss some coordinated bit changes that cancel in the sum; unlike CRC it does not guarantee detection of every same-length burst pattern.'], 'Sender checksum 11101111; receiver detects the stated error.')

h('Unit III | Long-answer frameworks',2)
qa('Subnetting and VLSM (7 marks)','State host requirement; choose smallest h satisfying 2^h−2≥hosts; prefix=32−h; allocate largest groups first on aligned boundaries. For each subnet list network/prefix, mask, first/last host, broadcast. Reserve network and broadcast addresses. Verify no overlaps and enough blocks.')
qa('Worked VLSM: 192.168.20.0/24 for 50, 25, 10 hosts','Allocate largest first. 50 hosts needs /26 (62 usable): 192.168.20.0/26, hosts .1–.62, broadcast .63. 25 needs /27 (30): .64/27, hosts .65–.94, broadcast .95. 10 needs /28 (14): .96/28, hosts .97–.110, broadcast .111. Remaining space is unused/reserved.')
qa('Worked VLSM: 192.168.20.0/24 for 60, 30, 14, 6 hosts','60→/26: .0–.63 (usable .1–.62). 30→/27: .64–.95 (usable .65–.94). 14→/28: .96–.111 (usable .97–.110). 6→/29: .112–.119 (usable .113–.118). For each block the first address is network and last is broadcast.')
qa('IPv4 fragmentation (7 marks)','Only fragment payload; maximum data per fragment=floor((MTU−header)/8)×8. Preserve Identification; set MF=1 except final; offset=prior payload bytes/8. Reassembly occurs at destination using source/destination/protocol/ID and offsets.')
qa('Worked fragmentation: 5000-byte IPv4 datagram, 20-byte header, MTU 1500','Original payload=4980 bytes. Max fragment payload=floor((1500−20)/8)×8=1480. Fragments: payload 1480,1480,1480,540 bytes; total sizes 1500,1500,1500,560. Offsets: 0,185,370,555. MF bits: 1,1,1,0. All share the same Identification.')
qa('ARP, DHCP, ICMP and NAT (7 marks)','Explain ARP broadcast/reply/cache; DHCP DORA and UDP ports 67/68; ICMP unreachable/time exceeded/echo and traceroute TTL; NAT static/dynamic/PAT with port translation. Distinguish local-destination ARP from gateway resolution for off-subnet destinations.')
qa('RIP, OSPF and BGP (7 marks)','RIP is distance vector using hop count, 16=infinity; loops mitigated by split horizon/poisoned reverse. OSPF is link state: Hello, LSA flooding, shared database, Dijkstra SPF. BGP is policy-based path vector between ASes, using AS_PATH to detect loops.')
qa('Dijkstra shortest path (7 marks)','Initialize source distance 0 and all others infinity. Repeatedly choose the unvisited node with smallest tentative distance; relax each outgoing edge d(v)=min(d(v),d(u)+w(u,v)); record predecessor; continue until all reachable nodes are finalized. Report path and total cost. Source question’s graph image is missing, so its numeric paths cannot be determined.')

h('Unit IV | Long-answer frameworks',2)
qa('TCP connection setup and close (7 marks)','Handshake: client SYN(seq=x); server SYN-ACK(seq=y,ack=x+1); client ACK(ack=y+1). For orderly close, each direction closes independently: FIN, ACK, FIN, ACK; TIME_WAIT permits delayed duplicates to expire. Label sequence and acknowledgment numbers in diagram.')
qa('TCP reliability and services (7 marks)','Byte-stream sequence numbers, cumulative ACKs, checksum, retransmission timer, duplicate-ACK fast retransmit, in-order reassembly, receiver window, congestion window, ports and full-duplex connection. Clarify flow control protects receiver; congestion control protects network.')
qa('TCP congestion control (7 marks)','Slow start grows cwnd approximately exponentially (doubling each RTT) until ssthresh. Congestion avoidance grows about one MSS per RTT. Three duplicate ACKs trigger fast retransmit/fast recovery; timeout reduces more sharply and resets cwnd to 1 MSS in classic teaching model. Draw cwnd versus RTT.')
qa('QoS, IntServ and DiffServ (7 marks)','Define QoS and bandwidth, delay, jitter, loss. IntServ/RSVP reserves per-flow path resources and can provide guarantees but requires state at routers. DiffServ marks traffic at edges and routers apply per-class PHB; scales well. EF serves low-delay traffic; AF provides differentiated assurance.')
qa('Traffic shaping and fairness (7 marks)','Leaky bucket smooths output to a fixed rate and buffers/drops excess. Token bucket adds tokens at rate r up to capacity B; traffic may burst while long-term average remains bounded. RED marks/drops early. Max-min fairness allocates equal rates until a flow’s demand is met, then redistributes.')

h('Unit V | Long-answer frameworks',2)
qa('DNS architecture and lookup (7 marks)','Draw client→recursive resolver→root→TLD→authoritative server; show referrals returning down to resolver and final answer to client. Explain hierarchy, zones, resource records, caching and TTL, recursive versus iterative queries, redundancy through multiple NS records.')
qa('Email architecture and MIME (7 marks)','MUA composes; SMTP submits/relays through MTAs; receiver’s server stores mailbox; IMAP or POP3 retrieves. MIME adds content type, multipart boundaries, and Base64/quoted-printable encoding for attachments/non-ASCII content.')
qa('FTP operation and modes (7 marks)','FTP uses persistent control TCP connection (server port 21) plus separate data connection. Active: server initiates data connection to client. Passive: client initiates both connections to advertised server port, generally NAT/firewall friendly. Mention plaintext FTP and secure alternatives.')
qa('WWW, HTTP/HTTPS and REST (7 marks)','Browser resolves DNS, connects to server, negotiates TLS for HTTPS, sends HTTP method/path/headers, receives status/headers/body, then requests linked assets. REST models resources via URIs, uniform HTTP methods, stateless requests, cacheability, and layered design.')
qa('Multimedia applications and QoS (7 marks)','On-demand streaming tolerates buffering; live streaming and interactive voice/video need low delay/jitter and modest loss. Codecs compress media; RTP transports real-time media, RTCP reports quality, RTSP can control streaming. Playout buffer smooths jitter at cost of delay.')

h('Unit III | Additional numerical worked examples',2)
worked('Department subnet plan: 25 departments, at least 50 hosts each, from 10.10.0.0/16','50 hosts; /26 gives 62 usable hosts; 6 subnet bits are borrowed relative to /16',[
'Mask is /26 = 255.255.255.192. Each subnet contains 64 addresses, 62 usable.',
'The /16 contains 2^(26−16)=1024 /26 subnets, enough for 25 departments.',
'Allocate the first 25 aligned /26 blocks: 10.10.0.0/26, .64/26, .128/26, .192/26, then 10.10.1.0/26 and onward.'], 'Use /26 per department; each supports 62 usable hosts.')
worked('Sliding-window example','32-byte frames; RTT=80 ms; bandwidth=128 kb/s',[
'Frame bits=32×8=256. BDP for RTT=128,000×0.08=10,240 bits.',
'Frames needed to cover the round trip≈10,240/256=40 frames. This assumes the question defines window using RTT and ignores ACK serialization.',
'Equivalent utilization rule: W≥1+2Tp/Tt when RTT≈2Tp. Round up to the next whole frame.'], 'About 40 outstanding frames for full utilization under the given RTT convention.')
worked('Stop-and-wait efficiency','Frame transmission time=20 ns; one-way propagation=30 ns; ACK time negligible',[
'Cycle time=20+2×30=80 ns.',
'Utilization=20/80=0.25.'], '25%')
worked('CSMA/CD minimum frame size','10 Mbps LAN; length=2 km; propagation speed=2×10^8 m/s',[
'One-way propagation=2000/(2×10^8)=10 μs.',
'Collision must be detectable over round-trip propagation: minimum frame transmission time=20 μs.',
'Minimum frame bits=10×10^6×20×10^-6=200 bits.'], '200 bits (25 bytes), assuming no repeater delays.')
worked('Satellite propagation speed from the question-bank data','Satellite height=42,000 km; stated round-trip time=120 ms',[
'Using the question’s intended approximation of four vertical legs, distance=4×42,000=168,000 km.',
'Speed=distance/time=168,000 km/0.12 s=1,400,000 km/s=1.4×10^9 m/s.',
'This exceeds the speed of light, which shows the stated distance/time or geometry is inconsistent. Real London/New York satellite propagation also needs the slant distances, not four vertical legs.'], 'The arithmetic result is 1.4×10^9 m/s, but the prompt data are physically impossible; confirm the intended value.')
worked('File transmission through three links and 1000 packets','1000 packets×1000 bits; 3 links; each 1 Mbps; each link 100 km; signal speed 10^8 m/s',[
'Each link transmission time per packet=1000/10^6=1 ms. Store-and-forward pipeline time=(P+k−1)Tt=(1000+3−1)×1 ms=1002 ms.',
'Propagation per link=100,000/(10^8)=1 ms; across 3 links=3 ms.',
'Total transmission plus propagation=1002+3=1005 ms.'], '1.005 s, assuming equal links, store-and-forward, and no processing/queueing delays.')
worked('Bandwidth-delay product','10 Mbps; one-way propagation delay 20 ms',[
'Convert units: 10 Mbps=10,000,000 bits/s; 20 ms=0.020 s.',
'BDP=10,000,000×0.020=200,000 bits. Divide by 8 for 25,000 bytes.'], '200,000 bits (25,000 bytes) in flight.')

h('Unit IV | Numericals worked step by step',2)
worked('Stop-and-wait for 12 frames','Frame transmission=2 ms; one-way propagation=8 ms; ACK time negligible',[
'One cycle takes Tt+2Tp=2+16=18 ms.',
'Twelve frames take 12×18=216 ms. The final frame’s ACK is included; if the exam counts only until the final data bit arrives, subtract the final 8 ms propagation/ACK wait according to the stated convention.',
'Utilization=2/18=0.1111=11.11%. Frame size in bits is not given, so numerical bit/s throughput cannot be determined; frame throughput is 1/0.018=55.56 frames/s.'], 'Total cycle time 216 ms; utilization 11.11%; 55.56 frames/s (bit/s needs frame size).')
worked('Ethernet frame delay','100 Mbps; 1500-byte frame; propagation delay=10 μs',[
'Frame length=1500×8=12,000 bits. Transmission delay=12,000/100,000,000=120 μs.',
'One-way last-bit arrival delay=transmission+propagation=120+10=130 μs.',
'If “successful delivery” means the entire frame has arrived, use 130 μs; if it asks first-bit arrival, that is 10 μs.'], 'Transmission=120 μs; total one-way frame delivery=130 μs.')
worked('UDP data 7488 bytes over Ethernet MTU 1500','UDP payload=7488; UDP header=8; IPv4 header=20',[
'The IP datagram is 20+8+7488=7516 bytes, so its IP payload is 7496 bytes. Each fragment can carry at most 1500−20=1480 bytes; 1480 is divisible by 8.',
'7496=5×1480+96, so six fragments are required.',
'The last fragment is 96 payload + 20 header = 116 bytes total.'], '6 fragments; last fragment total size 116 bytes.')
worked('UDP data 8880 bytes over MTU 1500','UDP payload=8880; UDP header=8; IPv4 header=20',[
'Original IP payload=8888 bytes (UDP header+user data). Max per fragment=1480 bytes.',
'Six full fragments carry 8880 bytes; the seventh carries 8 bytes. Total=7 fragments.',
'Last fragment offset=(6×1480)/8=1110.'], '7 fragments; last offset 1110; last total size 28 bytes.')
worked('TCP Reno cwnd trace','ssthresh=16 MSS, initial cwnd=1 MSS, no loss for 10 RTTs',[
'Slow start doubles per RTT: 1→2→4→8→16.',
'At threshold, congestion avoidance adds 1 MSS each RTT: RTTs 5–10 give 17,18,19,20,21,22 MSS.'], 'cwnd at end of RTT 10 = 22 MSS (using the question’s stated convention).')
worked('Token bucket burst time','Output link 10 Mbps; token fill 2 Mbps; bucket initially 16 Mbit full',[
'Tokens drain only for traffic above the replenishment rate: 10−2=8 Mbit/s.',
'Time=16/8=2 seconds.'], '2 seconds at 10 Mbps.')
worked('Leaky bucket backlog','Input 5 Mbps for 3 seconds; drain 2 Mbps',[
'Backlog grows at 5−2=3 Mbps. In 3 s: 9 Mbit=1.125 MB (decimal units).',
'After arrivals stop, drain time=9/2=4.5 seconds.'], 'Backlog 9 Mbit (1.125 MB); drain time 4.5 s.')
worked('Max-min fairness','10 Mbps link; flow demands 7 and 4 Mbps',[
'Equal initial share=5 Mbps. Flow 2 only needs 4, so assign 4.',
'Remaining capacity=6 Mbps, assigned to flow 1 (below its 7 Mbps demand).'], 'Flow 1=6 Mbps; Flow 2=4 Mbps.')

h('Unit V | Key protocol/sequence summaries',2)
table(['Activity','Protocol/sequence'],[
('Send mail from client','SMTP submission to outgoing mail server'),('Retrieve mail','IMAP or POP3; IMAP keeps synchronized server mail'),('Open website by name','DNS lookup → transport connection → TLS if HTTPS → HTTP request/response'),('Domain lookup, cold iterative cache','Root referral → TLD referral → authoritative answer: 3 query/response pairs, assuming no extra delegation/address lookups'),('Non-persistent page with 5 images','1 HTML + 5 images = 6 objects, so at least 6 TCP connections'),('FTP passive','Client opens control connection; server returns passive endpoint; client opens data connection'),('HTTP status','301 permanent redirect; 404 not found; 500 server error'),('REST partial update','PATCH'),('RTP / RTSP','RTP carries real-time media; RTSP controls the streaming session')])

h('Question bank coverage map for Part C',1)
p('Each source long-answer prompt is covered by the model answer/framework named here. Repeated questions share a common complete answer, so learn the framework once and adapt examples to the exact wording.')
table(['Unit','Question numbers / subparts','Use this model answer'],[
('I','1(i,ii), 2(i,ii), 3(i,ii), 4(i,ii), 5(i,ii), 6(i,ii), 7(i,ii), 8(i,ii), 9, 10, 11, 12, 13, 14, 15','OSI/TCP-IP; layering/encapsulation; switching; physical/media/performance; commands/standards'),
('II','1(i,ii) through 15','ARQ; HDLC; PPP; switch learning/STP; Ethernet; CSMA/CD/CA; Bluetooth; CRC/Hamming/checksum'),
('III','1(i,ii) through 15','VLSM/subnetting; Dijkstra; IPv4 fragmentation; DHCP/ARP/ICMP/NAT; BGP; RIP; routing algorithms'),
('IV','1(i,ii) through 15','TCP/UDP; handshake/termination; congestion control; QoS/IntServ/DiffServ; shaping/fairness; traffic analysis'),
('V','1(i,ii) through 15','DNS; email/MIME; Telnet; FTP; HTTP/HTTPS; REST; WWW; multimedia/QoS')])

h('Source issues and careful corrections',1)
bullets([
'Unit I Part A Q2 and Unit IV Part A Q18 depend on matching figures/tables not present in the extracted question-bank text; the guide marks these rather than fabricating an option.',
'Unit II Part B Q4 omits the numerical link rate and propagation speed. Its minimum-frame formula is 2×(one-way propagation delay)×rate; the complete 10 Mbps example is included.',
'Unit I Part B Q16 gives enough data for total distance 4×42,000 km = 168,000 km and speed 168,000/0.12 = 1.4×10^6 km/s, but that result is physically inconsistent with a real satellite path; likely the stated geometry/time is erroneous. Confirm the intended question with instructor.',
'Unit I Part B Q19 has incomplete typesetting in the PDF. Under the stated 3 links and 1000 packets: transmission=(1000+3−1)×1000/10^6=1.002 s; propagation=3×100 km/10^8 m/s=3 ms; total=1.005 s, if store-and-forward and no additional delays.',
'Unit III long-answer Q1 asks 25 departments × 50 hosts from 10.10.0.0/16: /26 gives 62 usable hosts and enough blocks.',
'Unit III long-answer Q2(i), Q9, Q10, and Q15 rely on diagrams/tables absent in the PDF text. Apply Dijkstra/distance-vector method, but numerical answers cannot be recovered without those figures.',
'Unit III Q5(i) gives incomplete private-IP strings and omits the actual public pool/table; dynamic NAT supports at most 10 simultaneous mappings if there are 10 available public addresses. Extra hosts wait/fail unless mappings expire or PAT is used.',
'Unit III Q5(ii) route table is poorly laid out. Select the shortest AS_PATH only when policy/local preference and other BGP attributes tie; path length alone is not always the decisive BGP rule.',
'Unit III Part B Q17 and unit IV Part B Q6/Q13 have ambiguities in ACK/cwnd timing conventions. State the assumption used in the exam answer.',
'Unit IV Part A Q11 correct fragmentation gives six fragments; the final IPv4 fragment totals 116 bytes including its 20-byte header, matching option c.',
'Unit I Part A Q17 with 4 hops and 15 packets: pipelined total=(4+15−1)×2=36 ms; option d.',
'Unit I Part B Q18: four switches create five links, so one packet takes 5L/R when propagation is negligible.',
'Unit I Part B Q20: 10 Mbps×20 ms=200,000 bits=25,000 bytes one-way BDP.',
'Unit II Part B Q10: 128 kbps×80 ms=10,240 bits=40 frames of 256 bits, assuming RTT is the relevant window cycle.',
'Unit II Part B Q16: BDP=10^9×0.01=10^7 bits; divide by 1000 bits/frame to obtain about 10,000 frames in flight (given frame size).'
])
h('Last-day revision checklist',1)
bullets(['Memorize layer functions, TCP/IP vs OSI, and encapsulation order.','Practice BDP, transmission/propagation delay, stop-and-wait utilization, window sizing, subnetting, fragmentation, CRC, checksum, and token/leaky bucket calculations.','For each routing protocol, remember its algorithm, metric/attributes, strengths, and loop behavior.','Draw the TCP handshake, DHCP DORA, ARP exchange, DNS hierarchy, HDLC frame, and RTS/CTS sequence from memory.','In every numerical answer, write units, formula, substitution, intermediate values, and a boxed final result.'])

d.save(OUT)
print(OUT)
