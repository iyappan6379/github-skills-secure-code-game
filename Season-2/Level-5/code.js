// Welcome to Secure Code Game Season-2/Level-5!

// This is the last level of this season, good luck!

var CryptoAPI = (function() {
	var encoding = {
		a2b: function(a) {},
		b2a: function(b) {}
	};

	var API = {
		sha1: {
			name: 'sha1',
			identifier: '2b0e03021a',
			size: 20,
			block: 64,
			hash: function(s) {
				// FIX 1: hash() must only be called with a string. Without
				// this check, a malicious caller can pass an object whose
				// toString() is a function, and it gets executed.
				if (typeof s !== "string") {
					throw "Error: CryptoAPI.sha1.hash() should be called with a 'normal' parameter (i.e., a string)";
				}
				var len = (s += '\x80').length,
					blocks = len >> 6,
					chunk = len & 63,
					res = "",
					i = 0,
					j = 0,
					H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0],
					// FIX 3: w must hold 80 words (blocks of 64 bytes are
					// expanded to 80 words). An empty array lets an attacker
					// overwrite the array's length / prototype via the
					// w[(i>>2)&15] writes and corrupt the computation.
					w = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];
				while (chunk++ != 56) {
					s += "\x00";
					if (chunk == 64) {
						blocks++;
						chunk = 0;
					}
				}
				for (s += "\x00\x00\x00\x00", chunk = 3, len = 8 * (len - 1); chunk >= 0; chunk--) {
					s += encoding.b2a(len >> (8 * chunk) & 255);
				}
				for (i = 0; i < s.length; i++) {
					j = (j << 8) + encoding.a2b(s[i]);
					if ((i & 3) == 3) {
						w[(i >> 2) & 15] = j;
						j = 0;
					}
					// FIX 2: call the round function through a local
					// reference captured at load time, not through the
					// publicly reachable CryptoAPI.sha1._round, which an
					// attacker can replace with arbitrary code.
					if ((i & 63) == 63) internalRound(H, w);
				}
				for (i = 0; i < H.length; i++)
					for (j = 3; j >= 0; j--)
						res += encoding.b2a(H[i] >> (8 * j) & 255);
				return res;
			}, // End "hash"
			_round: function(H, w) {}
		} // End "sha1"
	}; // End "API"

	var internalRound = API.sha1._round;

	return API; // End body of anonymous function
})(); // End "CryptoAPI"
