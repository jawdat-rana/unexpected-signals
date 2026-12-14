On 2 December 2026 the American NSA, CISA and the White House cyber office told organisations to speed up their move to post-quantum cryptography. Markets didn't take it calmly: Bitcoin fell about 12% in a day. The worry isn't new, and it isn't about tomorrow. A large enough quantum computer would break the encryption that protects almost every website today. Nobody has one yet. But traffic that is recorded now can be decrypted later, once someone does. Security agencies call this "harvest now, decrypt later".

The fix already exists, and your browser already supports it. So I asked a simple question of every Dutch government organisation with a website: does it accept a quantum-safe connection today?

{{ signal value="22%" label="of Dutch municipalities offer a quantum-safe connection on their website. Central government: 83%. Dutch banks: all six I checked." }}

## What I tested

When your browser opens a secure website, the two sides first agree on a secret key. Chrome, Edge and Firefox can do that since 2024, Safari since 2025, with a hybrid method called X25519MLKEM768. It combines the classic method with ML-KEM, the quantum-resistant algorithm the US standards body NIST published in August 2024 (FIPS 203). If the server supports it, your connection is protected against "harvest now, decrypt later". If not, the browser quietly falls back to the classic method, and nothing on screen tells you.

My scanner connects to each website and offers only the hybrid method. If the server accepts, the site counts as ready. I took the website of every active organisation in the government almanac (Register van Overheidsorganisaties): all 342 municipalities and the 3 Caribbean public bodies, 12 provinces, 21 water boards, ministries and other central bodies, independent agencies (ZBOs) and 333 regional bodies such as safety regions and joint arrangements. That's 888 organisations; 886 answered.

## Who is ready

{{ chart src="charts/groups.js" data="data/groups.csv" title="The closer to The Hague, the more likely it's ready" subtitle="Share of websites that accept a quantum-safe key exchange (X25519MLKEM768), per type of organisation, 14 December 2026" source="Own scan; Register van Overheidsorganisaties (CC0)" note="Banks and companies are a small comparison set, not a sample. Hover or tap a bar for the counts." size="wide" }}

Central government leads: 68 of 82 websites. rijksoverheid.nl, the police, RDW and DigiD are ready. DUO, SVB and CBS are not. UWV switched it on between 9 and 14 December. Among municipalities it's 76 of 345. Amsterdam, Rotterdam and The Hague are ready; Utrecht is not.

## The unexpected part: it's the host, not the town hall

Most municipalities don't run their own web servers. A handful of hosting companies and website suppliers serve hundreds of them. When I grouped the results by the network a website runs on, the pattern was hard to miss.

{{ chart src="charts/hosts.js" data="data/hosts.csv" title="Some networks are almost all ready, others not at all" subtitle="Government websites per hosting network, 14 December 2026: ready (red) and not ready (grey). Networks with at least 10 government websites." source="Own scan; network from Team Cymru IP-to-ASN lookup" note="A network is where the website's IP address lives. That can be the supplier's own data centre or a cloud it rents. Hover or tap a bar for the number of municipalities." size="wide" }}

On Cloudflare, Akamai, Google and Prolocation almost every government website is ready. On Eurofiber, TrueFullstaq, Visma Roxit and BIT not a single one is. Amazon's network hosts more government websites than any other, 122, and only 9 of them are ready: 84 are municipal websites, most of them on one shared setup.

That doesn't mean the cloud provider is behind. Both Amazon's and Microsoft's networks have ready government sites in this scan; whether a site uses the hybrid method depends on how the supplier set up its servers. Microsoft's network shows it: 40 of 48 sites are ready, but CBS and SVB on the same network are not.

The software is mostly there. Of the 568 organisations whose website isn't ready, 535 already use TLS 1.3, the version of the protocol that carries the hybrid method. For most of them, being ready is a configuration change or a software update by their host, not a new project.

It also changes quickly. In a smaller test scan on 8 December, rijksoverheid.nl (without www), igj.nl, justid.nl and nlarbeidsinspectie.nl weren't ready. By the next night all four were, after their shared host switched the hybrid method on. It goes both ways: between 9 and 14 December UWV and the Netherlands Institute for Public Safety switched it on, while seven smaller sites on three hosts switched it off again.

## Why it matters, and why it isn't panic

A government website mostly shows public information. The risk is in what people send it: contact forms, objections, applications, uploads, logins. If that traffic is recorded today, it could be readable in ten or fifteen years. For most of it that won't matter. For some, such as medical, financial or youth care details, it will.

Europe has set a timetable. In June 2025 the EU member states, in a group co-chaired by the Netherlands, agreed that every member state should start moving to post-quantum cryptography by the end of 2026, and protect high-risk systems by the end of 2030. The Dutch security service AIVD, with TNO and CWI, advises in its PQC Migration Handbook that data which must stay confidential after 2030 should be protected with quantum-safe encryption as soon as possible.

The website is the easiest part. Certificates, e-mail, VPNs, internal systems and the applications behind the forms all have to follow, and that takes years. But the website is the only part anyone can check from outside, and it shows who has started.

## What the scan can't tell you

| Limit | What it means here |
| --- | --- |
| One website per organisation | I tested the main website in the almanac. A municipality can have a ready main site and a not-ready portal for permits or benefits, or the other way round. |
| Key exchange only | The certificates that prove a site is real are still classical everywhere I looked (RSA or ECDSA). No browser supports post-quantum certificates yet, so nobody can be "ready" there. |
| A point in time | Hosts switch the hybrid method on in one go. These numbers can change overnight; I'll rerun the scan and keep the history. |
| Network, not supplier | The network says where a server lives, not who built or manages the website. I don't name website suppliers. |
| Small comparison set | The 6 banks and 10 companies are well-known names I chose, not a representative sample of Dutch business. |

## How I did it

The list of organisations is the full export of the [Register van Overheidsorganisaties](https://organisaties.overheid.nl/) (CC0), filtered to active organisations of the types above, using the first website listed for each. A small Go program, run in GitHub Actions, connects to each site (with and without www) and offers only the X25519MLKEM768 key exchange with TLS 1.3. An organisation counts as ready if either address accepts. A second, normal connection records the TLS version, the certificate and the IP address; the network comes from Team Cymru's public IP-to-ASN lookup. The figures in this story come from the scan of 14 December 2026 at 10:10 Amsterdam time; earlier scans on 9 and 11 December gave nearly the same picture. Organisations whose site timed out are left out; where the network lookup failed, I used the network found for the same IP address in an earlier scan. Every scan is kept, so changes can be tracked.

I didn't log in, submit forms or test anything beyond the handshake every browser makes. The code, the organisation list and every scan are in [`analysis/pq-readiness`](https://github.com/jawdat-rana/unexpected-signals/tree/main/analysis/pq-readiness).
