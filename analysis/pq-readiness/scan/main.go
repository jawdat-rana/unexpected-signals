// pqscan checks which websites offer post-quantum key exchange in TLS.
//
// Usage: go run . DOMAINS_CSV... > results.csv
//
// For each domain it tries the apex and www. host on port 443. Two handshakes per host:
//  1. offering only X25519MLKEM768 (the hybrid post-quantum group browsers use). If the
//     server completes it, the server supports post-quantum key exchange.
//  2. a normal handshake (Go's defaults) to record the TLS version, the certificate's key
//     type and issuer, and the IP address.
//
// Certificates are not validated: we record what the server offers, not whether it is trusted.
// The hosting network (AS number and name) comes from Team Cymru's public DNS lookup.
package main

import (
	"crypto/ecdsa"
	"crypto/ed25519"
	"crypto/rsa"
	"crypto/tls"
	"encoding/csv"
	"errors"
	"fmt"
	"net"
	"os"
	"sort"
	"strings"
	"sync"
	"time"
)

const timeout = 8 * time.Second

type result struct {
	domain, host, organisation, orgID, group string
	pq                                       string // yes / no / unreachable
	tlsVersion, certKey, issuer, ip          string
	asn, asName, pqError                     string
}

func handshake(host string, cfg *tls.Config) (*tls.Conn, error) {
	d := &net.Dialer{Timeout: timeout}
	conn, err := tls.DialWithDialer(d, "tcp", net.JoinHostPort(host, "443"), cfg)
	if err != nil {
		return nil, err
	}
	return conn, nil
}

func keyType(c *tls.ConnectionState) string {
	if len(c.PeerCertificates) == 0 {
		return ""
	}
	switch k := c.PeerCertificates[0].PublicKey.(type) {
	case *rsa.PublicKey:
		return fmt.Sprintf("RSA-%d", k.N.BitLen())
	case *ecdsa.PublicKey:
		return "ECDSA-" + k.Curve.Params().Name
	case ed25519.PublicKey:
		return "Ed25519"
	}
	return "other"
}

func asnOf(ip string) (string, string) {
	p := net.ParseIP(ip).To4()
	if p == nil {
		return "", ""
	}
	q := fmt.Sprintf("%d.%d.%d.%d.origin.asn.cymru.com", p[3], p[2], p[1], p[0])
	txt, err := net.LookupTXT(q)
	if err != nil || len(txt) == 0 {
		return "", ""
	}
	asn := strings.TrimSpace(strings.Split(strings.Split(txt[0], "|")[0], " ")[0])
	name := ""
	if t, err := net.LookupTXT("AS" + asn + ".asn.cymru.com"); err == nil && len(t) > 0 {
		parts := strings.Split(t[0], "|")
		name = strings.TrimSpace(parts[len(parts)-1])
	}
	return asn, name
}

func short(err error) string {
	var ne net.Error
	switch {
	case errors.As(err, &ne) && ne.Timeout():
		return "timeout"
	case strings.Contains(err.Error(), "no such host"):
		return "no DNS"
	case strings.Contains(err.Error(), "connection refused"):
		return "refused"
	}
	s := err.Error()
	if i := strings.LastIndex(s, ": "); i >= 0 {
		s = s[i+2:]
	}
	if len(s) > 80 {
		s = s[:80]
	}
	return s
}

func scan(host string, r *result) {
	r.host = host
	pqCfg := &tls.Config{ServerName: host, InsecureSkipVerify: true, MinVersion: tls.VersionTLS13,
		CurvePreferences: []tls.CurveID{tls.X25519MLKEM768}}
	if c, err := handshake(host, pqCfg); err == nil {
		r.pq = "yes"
		c.Close()
	} else {
		r.pqError = short(err)
	}
	c, err := handshake(host, &tls.Config{ServerName: host, InsecureSkipVerify: true})
	if err != nil {
		if r.pq == "" {
			r.pq = "unreachable"
		}
		if r.pqError == "" {
			r.pqError = short(err)
		}
		return
	}
	defer c.Close()
	if r.pq == "" {
		r.pq = "no"
	}
	st := c.ConnectionState()
	r.tlsVersion = tls.VersionName(st.Version)
	r.certKey = keyType(&st)
	if len(st.PeerCertificates) > 0 && len(st.PeerCertificates[0].Issuer.Organization) > 0 {
		r.issuer = st.PeerCertificates[0].Issuer.Organization[0]
	}
	r.ip, _, _ = net.SplitHostPort(c.RemoteAddr().String())
	r.asn, r.asName = asnOf(r.ip)
}

func main() {
	var targets []result
	for _, path := range os.Args[1:] {
		f, err := os.Open(path)
		if err != nil {
			panic(err)
		}
		rows, err := csv.NewReader(f).ReadAll()
		f.Close()
		if err != nil {
			panic(err)
		}
		for _, row := range rows[1:] {
			for _, h := range []string{row[0], "www." + row[0]} {
				targets = append(targets, result{domain: row[0], host: h, organisation: row[1], orgID: row[2], group: row[3]})
			}
		}
	}
	jobs := make(chan int)
	var wg sync.WaitGroup
	for w := 0; w < 32; w++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := range jobs {
				scan(targets[i].host, &targets[i])
			}
		}()
	}
	for i := range targets {
		jobs <- i
	}
	close(jobs)
	wg.Wait()
	sort.SliceStable(targets, func(i, j int) bool { return targets[i].host < targets[j].host })
	w := csv.NewWriter(os.Stdout)
	w.Write([]string{"domain", "host", "organisation", "org_id", "group", "pq_key_exchange", "tls_version",
		"cert_key", "cert_issuer", "ip", "asn", "as_name", "pq_error"})
	for _, r := range targets {
		w.Write([]string{r.domain, r.host, r.organisation, r.orgID, r.group, r.pq, r.tlsVersion,
			r.certKey, r.issuer, r.ip, r.asn, r.asName, r.pqError})
	}
	w.Flush()
}
