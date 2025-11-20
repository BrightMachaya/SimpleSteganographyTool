import os
import hashlib
import struct

class SimpleSteganography:
    @staticmethod
    def hide_file(cover_path, secret_path, output_path):
        """
        Hide a file inside another file using simple concatenation with markers
        """
        try:
            # Read both files
            with open(cover_path, 'rb') as f:
                cover_data = f.read()
            
            with open(secret_path, 'rb') as f:
                secret_data = f.read()
            
            # Get file info
            secret_filename = os.path.basename(secret_path)
            secret_size = len(secret_data)
            
            # Create header with verification
            header = SimpleSteganography._create_header(secret_filename, secret_size, secret_data)
            
            # Combine: [COVER_DATA] + [MARKER] + [HEADER] + [SECRET_DATA]
            marker = b'STEG_MARKER_v2_'
            combined_data = cover_data + marker + header + secret_data
            
            # Write output file
            with open(output_path, 'wb') as f:
                f.write(combined_data)
            
            return True
            
        except Exception as e:
            raise Exception(f"Failed to hide file: {str(e)}")
    
    @staticmethod
    def extract_file(encoded_path, output_dir):
        """
        Extract hidden file from encoded file and recover original cover
        """
        try:
            # Read encoded file
            with open(encoded_path, 'rb') as f:
                data = f.read()
            
            # Find the marker
            marker = b'STEG_MARKER_v2_'
            if marker not in data:
                return None, None, "No hidden file found - invalid marker"
            
            marker_pos = data.index(marker)
            
            # Extract original cover file (everything before marker)
            original_cover_data = data[:marker_pos]
            
            # Extract header and secret data (everything after marker)
            secret_section = data[marker_pos + len(marker):]
            
            # Parse header
            header_size = struct.unpack('<I', secret_section[:4])[0]
            header_data = secret_section[4:4 + header_size]
            secret_data = secret_section[4 + header_size:]
            
            # Parse header fields
            filename_size = struct.unpack('<I', header_data[:4])[0]
            secret_filename = header_data[4:4 + filename_size].decode('utf-8')
            expected_size = struct.unpack('<Q', header_data[4 + filename_size:12 + filename_size])[0]
            checksum = header_data[12 + filename_size:44 + filename_size]
            
            # Verify size
            if len(secret_data) != expected_size:
                return None, None, f"Size mismatch: expected {expected_size} bytes, got {len(secret_data)} bytes"
            
            # Verify checksum
            actual_checksum = hashlib.md5(secret_data).digest()
            if actual_checksum != checksum:
                return None, None, "File corrupted - checksum mismatch"
            
            # Save extracted secret file
            secret_output_path = os.path.join(output_dir, secret_filename)
            with open(secret_output_path, 'wb') as f:
                f.write(secret_data)
            
            # Save original cover file
            cover_output_path = os.path.join(output_dir, f"original_{os.path.basename(encoded_path)}")
            with open(cover_output_path, 'wb') as f:
                f.write(original_cover_data)
            
            return secret_output_path, cover_output_path, f"Successfully extracted {secret_filename}"
            
        except Exception as e:
            return None, None, f"Extraction failed: {str(e)}"
    
    @staticmethod
    def _create_header(filename, size, data):
        """
        Create a header with filename, size, and checksum
        """
        # Calculate checksum
        checksum = hashlib.md5(data).digest()
        
        # Encode filename
        filename_bytes = filename.encode('utf-8')
        filename_size = len(filename_bytes)
        
        # Pack header: [header_size(4)] + [filename_size(4)] + [filename] + [file_size(8)] + [checksum(32)]
        header_data = struct.pack('<I', filename_size) + filename_bytes + struct.pack('<Q', size) + checksum
        header_size = len(header_data)
        
        return struct.pack('<I', header_size) + header_data