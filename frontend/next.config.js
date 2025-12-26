/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  images: {
    remotePatterns: [
      // US Real Estate Sites
      {
        protocol: 'https',
        hostname: '**.zillow.com',
      },
      {
        protocol: 'https',
        hostname: '**.zillowstatic.com',
      },
      {
        protocol: 'https',
        hostname: '**.redfin.com',
      },
      {
        protocol: 'https',
        hostname: '**.realtor.com',
      },
      {
        protocol: 'https',
        hostname: '**.rdc.moveaws.com',
      },
      // Canadian Real Estate Sites
      {
        protocol: 'https',
        hostname: '**.housesigma.com',
      },
      {
        protocol: 'https',
        hostname: 'cache*.housesigma.com',
      },
      {
        protocol: 'https',
        hostname: 'static.housesigma.com',
      },
      {
        protocol: 'https',
        hostname: '**.realtor.ca',
      },
      {
        protocol: 'https',
        hostname: '**.zolo.ca',
      },
      {
        protocol: 'https',
        hostname: '**.zoocasa.com',
      },
      // Other Services
      {
        protocol: 'https',
        hostname: '**.rightmove.co.uk',
      },
      {
        protocol: 'https',
        hostname: '**.rea-group.com',
      },
      {
        protocol: 'https',
        hostname: '**.realestate.com.au',
      },
      {
        protocol: 'https',
        hostname: 'firebasestorage.googleapis.com',
      },
      // Image CDNs
      {
        protocol: 'https',
        hostname: '**.cloudinary.com',
      },
      {
        protocol: 'https',
        hostname: '**.imgur.com',
      },
    ],
  },
  experimental: {
    esmExternals: 'loose',
  },
  webpack: (config, { isServer }) => {
    if (!isServer) {
      config.resolve.fallback = {
        ...config.resolve.fallback,
        fs: false,
        net: false,
        tls: false,
        undici: false,
      };
    }

    // Exclude problematic modules from bundling
    config.externals = config.externals || [];
    if (!isServer) {
      config.externals.push({
        'undici': 'commonjs undici',
      });
    }

    return config;
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
    NEXT_PUBLIC_FIREBASE_API_KEY: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
    NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
    NEXT_PUBLIC_FIREBASE_PROJECT_ID: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
    NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET,
    NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
    NEXT_PUBLIC_FIREBASE_APP_ID: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
  },
};

module.exports = nextConfig;
