# 06. Network and host communications

Maps to the NET domain (NET-01 to NET-11), with links to CRY-10 and MON-03.

## 1. Approach

Network verification for terminals is mostly configuration review plus controlled, authorised validation from the terminal segment in the lab or in an agreed window. You are checking that the design makes it hard to get from a terminal port to anything valuable, and hard to impersonate a terminal or the host.

Gather first: network diagrams, VLAN and addressing plan, firewall rule exports, switch configuration for terminal ports, tunnel configuration, TLS profile for the host protocol, remote support design, and the list of servers that talk to terminals.

## 2. Segmentation and firewall (NET-01, NET-02)

- Terminals are in dedicated VLANs, not shared with user, voice, camera or guest traffic. Remote sites may combine devices on a router, so check the router design too.
- Inter-VLAN and site-to-core traffic passes a firewall with default deny.
- Rules: each rule has a flow owner, purpose and review date. Look for any-any rules, wide subnets and stale entries.
- Outbound internet from terminals is denied. Updates come from internal distribution points.

Verification from the terminal segment (lab or agreed window): from a test host in the segment, confirm that only the documented destinations and ports are reachable. Use a documented list of expected flows, and report deviations. Do not scan production beyond the agreed addresses.

## 3. Port-level access control (NET-03, NET-10)

- 802.1X with certificates, MAC authentication bypass lists with controls, or port security that limits MAC addresses. Unused ports are shut down.
- DHCP snooping, dynamic ARP inspection and IP source guard where the switches support them.
- Alerting: a new device on a terminal port, or a terminal appearing on a different port, raises an alert.
- Site wireless survey: periodically check for rogue access points and unexpected radios near terminals.

## 4. Encrypted site-to-host paths (NET-04)

- Tunnel type: IPsec, MACsec on supported links, or an equivalent private design.
- Review algorithms, key lifetimes and authentication. Prefer certificates or strong pre-shared keys that are unique per site.
- Confirm behaviour on tunnel failure: traffic stops, no clear-text fallback.

## 5. Host protocol protection (NET-05, NET-06)

Terminals speak a host protocol such as NDC, DDC or an ISO 8583 variant.

Verify:

1. **Transport**: TLS 1.2 or 1.3 only, strong cipher suites, no renegotiation issues, no legacy protocols enabled.
2. **Mutual authentication**: the host requires a client certificate unique to the terminal, and the terminal validates the host.
3. **Message integrity**: MACs or equivalent on messages, sequence numbers, and timestamps. The terminal rejects approvals that are replayed, out of order or lack integrity protection.
4. **Error handling**: what the terminal does on timeouts and malformed responses. It must not dispense or credit on an ambiguous outcome. See CDM-05 and XFS-05.

Evidence: TLS configuration exports from both ends, certificate requirements, protocol specification extracts, and lab test results in a test environment that mirrors production.

## 6. Management, patching and EJ servers (NET-07)

- These servers are high-value because they can change every terminal.
- Verify placement in protected zones, administrative access through a jump host with MFA, hardening to the bank standard, patching and logging.
- Verify terminals can reach only the services they need, and that those services authenticate the terminals.
- Verify software packages are signed and distribution is integrity checked.

## 7. Remote support (NET-08)

- Document every path a person can use to reach a terminal remotely, including vendor tools.
- For each path: authentication with MFA, named accounts, ticket-bound approval per session, time limits, source restriction and recording.
- Test by reviewing three recent sessions end to end: ticket, approval, logs and recording.

## 8. Cellular and failover links (NET-09)

- Private APNs or tunnels over the carrier.
- SIM PIN, binding to the device, and policies for lost SIMs.
- Router administration restricted and logged. Firmware managed.
- Failover must not bypass the firewall or segmentation.

## 9. Egress and DNS (NET-11)

- Terminals resolve only internal names or are configured with IP addresses and a minimal host file approach where policy says so.
- Denied egress is logged. Review a sample for unexpected attempts.

## 10. Reporting tips

- Express findings as "path from X to Y exists" with the rule or configuration line that permits it.
- Group by site type: branch, off-site, third party hosted, mobile.
- Note which findings are fixable centrally (firewall rule) and which need on-site work.
